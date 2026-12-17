#!/usr/bin/env python3
"""GM01: Silnik GPU (PyTorch BF16 + SDPA) dla generowania prób M0, treningu SFT/DPO i inferencji ewaluacyjnej.

Uruchamiany wyłącznie na podzie GPU (Runpod, zakwas-gemini). Nie posiada dostępu do ukrytych testów ani wzorców testu.

Tryby:
  gpu_runner.py smoke          --data-dir /work/dane --out-dir /work/out
  gpu_runner.py gen-teacher    --data-dir /work/dane --out-dir /work/out
  gpu_runner.py eval-base      --data-dir /work/dane --out-dir /work/out
  gpu_runner.py train-and-eval --data-dir /work/dane --zbiory-dir /work/zbiory --out-dir /work/out
"""
import argparse
import hashlib
import json
import math
import os
import pathlib
import random
import time

os.environ["TOKENIZERS_PARALLELISM"] = "false"

import numpy as np
from safetensors.torch import load_file, save_file
import torch
from torch import nn
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
DEVICE = "cuda"
DTYPE = torch.bfloat16

RANK = 8
SCALE = 20.0
BATCH = 8
SFT_STEPS = 120
SFT_LR = 1e-5
DPO_STEPS = 60
DPO_LR = 5e-6
DPO_BETA = 0.1
DPO_NLL_LAMBDA = 0.2
MAX_NEW_TOKENS = 320
MAX_TRAIN_LEN = 1024

LINIE = [31, 32, 33]
POWTORZENIA = [1, 2, 3]
WARIANTY_A = ["U0", "W_m0", "W_m0_tok", "W_all"]
WARIANTY_B = ["U0_sft2", "U0_dpo", "U0_dpo_nll"]

T0 = "<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n<|im_start|>user\n"
T1 = "<|im_end|>\n<|im_start|>assistant\n"


def format_prompt(sygnatura: str, opis: str, exam: bool = False) -> str:
    libs = (
        "System, System.Numerics, System.Diagnostics, System.Collections.Generic, System.Linq, System.Text and System.Security.Cryptography"
        if exam
        else "System, System.Linq, System.Collections.Generic and System.Text"
    )
    return (
        T0
        + f"Write a C# method with exactly this signature:\n\n{sygnatura}\n\n{opis}\n\n"
        + f"Reply with the method only, in a single ```csharp code block. Do not add a class, a Main method, "
        + f"using directives or any explanation. {libs} are already imported."
        + T1
    )


def skrot_zadania(sygnatura: str, opis: str) -> str:
    return hashlib.sha256((sygnatura + "\n" + opis).encode("utf-8")).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: pathlib.Path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl_atomic(rows, path: pathlib.Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(path)


def write_json_atomic(obj, path: pathlib.Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(path)


def verify_no_leakage(rows, data_dir: pathlib.Path):
    skroty = {l.strip() for l in (data_dir / "test.skroty.txt").read_text(encoding="utf-8").splitlines() if l.strip()}
    szablony = {l.strip() for l in (data_dir / "test.szablony-nowe.txt").read_text(encoding="utf-8").splitlines() if l.strip()}
    assert len(skroty) == 540 and len(szablony) == 9, (len(skroty), len(szablony))
    seen = set()
    for r in rows:
        h = skrot_zadania(r["sygnatura"], r["opis"])
        assert h not in seen, f"duplikat w danych treningowych: {r['id']}"
        assert h not in skroty, f"PRZECIEK skrótu testowego: {r['id']}"
        assert r["szablon"] not in szablony, f"PRZECIEK szablonu testowego: {r['szablon']}"
        seen.add(h)


class LoRALinear(nn.Module):
    """Identyczna parametryzacja LoRA jak w E03–E05 i RP03 (r=8, scale=20, dropout=0, float32 A/B)."""

    def __init__(self, base: nn.Linear):
        super().__init__()
        self.base = base
        self.lora_a = nn.Parameter(torch.empty((base.in_features, RANK), device=DEVICE, dtype=torch.float32))
        self.lora_b = nn.Parameter(torch.empty((RANK, base.out_features), device=DEVICE, dtype=torch.float32))
        self.enabled = True
        self.restart()

    @torch.no_grad()
    def restart(self):
        bound = 1.0 / math.sqrt(self.base.in_features)
        self.lora_a.uniform_(-bound, bound)
        self.lora_b.zero_()

    def forward(self, x):
        out = self.base(x)
        if self.enabled:
            low = (x @ self.lora_a.to(x.dtype)) @ self.lora_b.to(x.dtype)
            out = out + SCALE * low
        return out


def load_model_and_tokenizer(model_path: str = MODEL_ID):
    t0 = time.monotonic()
    tok = AutoTokenizer.from_pretrained(model_path)
    tok.padding_side = "left"
    assert tok.pad_token_id == 151643 and tok.eos_token_id == 151645, (tok.pad_token_id, tok.eos_token_id)

    try:
        model = AutoModelForCausalLM.from_pretrained(
            model_path,
            dtype=DTYPE,
            attn_implementation="sdpa",
        ).to(DEVICE)
    except TypeError:
        model = AutoModelForCausalLM.from_pretrained(
            model_path,
            torch_dtype=DTYPE,
            attn_implementation="sdpa",
        ).to(DEVICE)
    model.requires_grad_(False)
    model.config.use_cache = True

    wrappers = {}
    allowed = {"q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"}
    for name, mod in list(model.model.named_modules()):
        if not isinstance(mod, nn.Linear):
            continue
        parent, leaf = name.rsplit(".", 1)
        assert leaf in allowed, name
        w = LoRALinear(mod)
        setattr(model.model.get_submodule(parent), leaf, w)
        wrappers["model." + name] = w

    assert len(wrappers) == 28 * 7 == 196, len(wrappers)
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    assert trainable == 9_232_384, trainable
    torch.cuda.synchronize()
    print(f"Loaded {MODEL_ID} in {time.monotonic() - t0:.2f}s, GPU={torch.cuda.get_device_name(0)}, trainable={trainable}", flush=True)
    return model, tok, wrappers


def set_lora_enabled(wrappers, enabled: bool):
    for w in wrappers.values():
        w.enabled = enabled


def get_lora_params(wrappers):
    return {f"{name}.{k}": getattr(w, k) for name, w in wrappers.items() for k in ("lora_a", "lora_b")}


def lora_fingerprint(params) -> str:
    h = hashlib.sha256()
    for name in sorted(params):
        h.update(params[name].detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def save_lora(wrappers, path: pathlib.Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    params = get_lora_params(wrappers)
    tmp = path.with_suffix(path.suffix + ".tmp")
    save_file({k: v.detach().cpu() for k, v in params.items()}, str(tmp))
    tmp.replace(path)
    return sha256_file(path)


def load_lora(wrappers, path: pathlib.Path):
    tensors = load_file(str(path), device=DEVICE)
    params = get_lora_params(wrappers)
    assert set(tensors.keys()) == set(params.keys())
    with torch.no_grad():
        for k, p in params.items():
            p.copy_(tensors[k])


def build_schedule(n_items: int, steps: int, seed: int):
    """Deterministyczne wsady po 8 różnych przykładów na każdy krok (równomierne przejścia)."""
    rng = np.random.default_rng(seed)
    total = steps * BATCH
    counts = np.full(n_items, total // n_items, dtype=np.int64)
    counts[rng.permutation(n_items)[: total % n_items]] += 1
    items = []
    for rep in range(int(counts.max())):
        idx = list(map(int, rng.permutation(np.flatnonzero(counts > rep))))
        items.extend(idx)
    batches = [items[i : i + BATCH] for i in range(0, total, BATCH)]
    # Usuń ewentualny duplikat w pojedynczym wsadzie na granicy epok
    for j, b in enumerate(batches):
        for slot, val in enumerate(b):
            if val in b[:slot]:
                swapped = False
                for other, row in enumerate(batches):
                    if other == j or val in row:
                        continue
                    for pos, cand in enumerate(row):
                        if cand not in b:
                            b[slot], row[pos] = cand, val
                            swapped = True
                            break
                    if swapped:
                        break
                assert swapped
    assert all(len(set(b)) == BATCH for b in batches)
    assert len(batches) == steps
    return batches


def encode_sft_dataset(rows, tok):
    eos = tok.eos_token_id
    items = []
    prompt_toks = []
    resp_toks = []
    for r in rows:
        p_ids = tok.encode(format_prompt(r["sygnatura"], r["opis"], exam=False), add_special_tokens=False)
        y_ids = tok.encode(r["odpowiedz"], add_special_tokens=False) + [eos]
        assert p_ids[0] == 151644 and y_ids[-1] == eos and len(p_ids) + len(y_ids) <= MAX_TRAIN_LEN
        items.append((p_ids + y_ids, len(p_ids)))
        prompt_toks.append(len(p_ids))
        resp_toks.append(len(y_ids))
    return items, prompt_toks, resp_toks


def encode_dpo_dataset(rows, tok):
    eos = tok.eos_token_id
    items = []
    for r in rows:
        p_ids = tok.encode(format_prompt(r["sygnatura"], r["opis"], exam=False), add_special_tokens=False)
        c_ids = tok.encode(r["chosen"], add_special_tokens=False) + [eos]
        r_ids = tok.encode(r["rejected"], add_special_tokens=False) + [eos]
        assert len(p_ids) + len(c_ids) <= MAX_TRAIN_LEN and len(p_ids) + len(r_ids) <= MAX_TRAIN_LEN
        items.append((p_ids + c_ids, len(p_ids), p_ids + r_ids, len(p_ids)))
    return items


def seq_logp_batch(model, seqs, pad_id=151643):
    """Liczy sumę log-prawdopodobieństw tokenów odpowiedzi (+ EOS) oraz liczbę tokenów odpowiedzi dla listy (ids, prompt_len)."""
    max_len = max(len(ids) for ids, _ in seqs)
    pad_len = math.ceil(max_len / 16) * 16
    bsz = len(seqs)
    x = torch.full((bsz, pad_len), pad_id, dtype=torch.long, device=DEVICE)
    attn = torch.zeros((bsz, pad_len), dtype=torch.long, device=DEVICE)
    positions = []
    labels = []
    seg_ids = []
    lengths = []
    for j, (ids, n_p) in enumerate(seqs):
        L = len(ids)
        x[j, :L] = torch.as_tensor(ids, dtype=torch.long, device=DEVICE)
        attn[j, :L] = 1
        resp_len = L - n_p
        positions.extend(range(j * pad_len + n_p - 1, j * pad_len + L - 1))
        labels.extend(ids[n_p:])
        seg_ids.extend([j] * resp_len)
        lengths.append(resp_len)

    pos_t = torch.as_tensor(positions, dtype=torch.long, device=DEVICE)
    lab_t = torch.as_tensor(labels, dtype=torch.long, device=DEVICE)
    seg_t = torch.as_tensor(seg_ids, dtype=torch.long, device=DEVICE)
    len_t = torch.as_tensor(lengths, dtype=torch.float32, device=DEVICE)

    hidden = model.model(input_ids=x, attention_mask=attn, use_cache=False, return_dict=True).last_hidden_state
    chosen_h = hidden.reshape(-1, hidden.shape[-1]).index_select(0, pos_t)
    logits = F.linear(chosen_h, model.lm_head.weight)
    token_nll = F.cross_entropy(logits.float(), lab_t, reduction="none")
    token_logp = -token_nll

    sum_logp = torch.zeros(bsz, dtype=torch.float32, device=DEVICE)
    sum_logp.scatter_add_(0, seg_t, token_logp)
    mean_nll = token_nll.mean()
    return sum_logp, len_t, mean_nll


def train_sft(model, wrappers, items, steps: int, lr: float, seed: int, init_from: pathlib.Path = None):
    set_lora_enabled(wrappers, True)
    model.config.use_cache = False
    model.train()

    if init_from is not None:
        load_lora(wrappers, init_from)
    else:
        torch.manual_seed(seed)
        for w in wrappers.values():
            w.restart()

    params = get_lora_params(wrappers)
    start_hash = lora_fingerprint(params)
    batches = build_schedule(len(items), steps, seed)
    opt = torch.optim.Adam(params.values(), lr=lr, betas=(0.9, 0.999), eps=1e-8, fused=True)
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    t0 = time.monotonic()

    losses = []
    tot_prompt = 0
    tot_label = 0
    for step, b_idx in enumerate(batches, 1):
        seqs = [items[i] for i in b_idx]
        for ids, n_p in seqs:
            tot_prompt += n_p
            tot_label += len(ids) - n_p
        opt.zero_grad(set_to_none=True)
        _, _, loss = seq_logp_batch(model, seqs)
        loss.backward()
        if step in (1, 2, steps):
            assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in params.values())
        opt.step()
        val = float(loss.detach())
        assert math.isfinite(val)
        losses.append(val)

    torch.cuda.synchronize()
    secs = time.monotonic() - t0
    end_hash = lora_fingerprint(params)
    assert end_hash != start_hash
    return {
        "mode": "sft",
        "steps": steps,
        "lr": lr,
        "seed": seed,
        "data_n": len(items),
        "n_prompts": tot_prompt,
        "n_labels": tot_label,
        "wall_s": round(secs, 3),
        "peak_gb": round(torch.cuda.max_memory_allocated() / 1e9, 3),
        "start_hash": start_hash,
        "end_hash": end_hash,
        "loss_first": round(losses[0], 5),
        "loss_last12": round(float(np.mean(losses[-12:])), 5),
        "losses": [round(x, 5) for x in losses],
    }


def train_dpo(model, wrappers, dpo_items, steps: int, lr: float, beta: float, nll_lambda: float, seed: int, init_from: pathlib.Path):
    set_lora_enabled(wrappers, True)
    load_lora(wrappers, init_from)
    params = get_lora_params(wrappers)
    start_hash = lora_fingerprint(params)

    # 1. Pre-compute zamrożonych logp referencyjnych (pi_ref = stan U0 na kroku 0)
    model.config.use_cache = False
    model.eval()
    ref_c = torch.empty(len(dpo_items), dtype=torch.float32, device=DEVICE)
    ref_r = torch.empty(len(dpo_items), dtype=torch.float32, device=DEVICE)
    t_ref0 = time.monotonic()
    with torch.no_grad():
        for s in range(0, len(dpo_items), 16):
            chunk = dpo_items[s : s + 16]
            c_seqs = [(x[0], x[1]) for x in chunk]
            r_seqs = [(x[2], x[3]) for x in chunk]
            lc, _, _ = seq_logp_batch(model, c_seqs)
            lr_val, _, _ = seq_logp_batch(model, r_seqs)
            ref_c[s : s + len(chunk)] = lc
            ref_r[s : s + len(chunk)] = lr_val
    torch.cuda.synchronize()
    t_ref = time.monotonic() - t_ref0

    # 2. Trening DPO
    model.train()
    batches = build_schedule(len(dpo_items), steps, seed)
    opt = torch.optim.Adam(params.values(), lr=lr, betas=(0.9, 0.999), eps=1e-8, fused=True)
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    t0 = time.monotonic()

    losses = []
    dpo_losses = []
    nll_losses = []
    margins = []
    reward_accs = []
    chosen_deltas = []
    tot_c_tok = 0
    tot_r_tok = 0

    for step, b_idx in enumerate(batches, 1):
        c_seqs = [(dpo_items[i][0], dpo_items[i][1]) for i in b_idx]
        r_seqs = [(dpo_items[i][2], dpo_items[i][3]) for i in b_idx]
        for ids, np_ in c_seqs:
            tot_c_tok += len(ids) - np_
        for ids, np_ in r_seqs:
            tot_r_tok += len(ids) - np_

        idx_t = torch.as_tensor(b_idx, dtype=torch.long, device=DEVICE)
        opt.zero_grad(set_to_none=True)

        # Mikro-akumulacja 2 x 4 pary (matematycznie identyczna ze wsadem 8, o połowę mniejszy szczyt VRAM)
        half = BATCH // 2
        step_loss = 0.0
        step_dpo = 0.0
        step_nll = 0.0
        step_margin = 0.0
        step_acc = 0.0
        step_cdelta = 0.0
        for micro in range(2):
            lo, hi = micro * half, (micro + 1) * half
            m_c = c_seqs[lo:hi]
            m_r = r_seqs[lo:hi]
            m_idx = idx_t[lo:hi]
            all_logp, all_len, _ = seq_logp_batch(model, m_c + m_r)
            pi_c = all_logp[:half]
            pi_r = all_logp[half:]
            c_len = all_len[:half]

            delta_c = pi_c - ref_c.index_select(0, m_idx)
            delta_r = pi_r - ref_r.index_select(0, m_idx)
            margin = delta_c - delta_r
            loss_dpo = F.softplus(-beta * margin).mean()
            nll_c = (-pi_c / c_len).mean()
            loss = (loss_dpo + nll_lambda * nll_c if nll_lambda > 0.0 else loss_dpo) * 0.5
            loss.backward()

            step_loss += float(loss.detach())
            step_dpo += 0.5 * float(loss_dpo.detach())
            step_nll += 0.5 * float(nll_c.detach())
            step_margin += 0.5 * float(margin.detach().mean())
            step_acc += 0.5 * float((margin.detach() > 0).float().mean())
            step_cdelta += 0.5 * float(delta_c.detach().mean())
            del all_logp, all_len, pi_c, pi_r, delta_c, delta_r, margin, loss_dpo, nll_c, loss

        if step in (1, 2, steps):
            assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in params.values())
        torch.nn.utils.clip_grad_norm_(params.values(), 1.0)
        opt.step()

        assert math.isfinite(step_loss)
        losses.append(step_loss)
        dpo_losses.append(step_dpo)
        nll_losses.append(step_nll)
        margins.append(step_margin)
        reward_accs.append(step_acc)
        chosen_deltas.append(step_cdelta)

    torch.cuda.synchronize()
    secs = time.monotonic() - t0
    end_hash = lora_fingerprint(params)
    assert end_hash != start_hash
    return {
        "mode": "dpo_nll" if nll_lambda > 0 else "dpo",
        "steps": steps,
        "lr": lr,
        "beta": beta,
        "nll_lambda": nll_lambda,
        "seed": seed,
        "pairs_n": len(dpo_items),
        "n_chosen_labels": tot_c_tok,
        "n_rejected_labels": tot_r_tok,
        "ref_precompute_s": round(t_ref, 3),
        "wall_s": round(secs, 3),
        "peak_gb": round(torch.cuda.max_memory_allocated() / 1e9, 3),
        "start_hash": start_hash,
        "end_hash": end_hash,
        "loss_first": round(losses[0], 5),
        "loss_last12": round(float(np.mean(losses[-12:])), 5),
        "dpo_loss_last12": round(float(np.mean(dpo_losses[-12:])), 5),
        "nll_chosen_first": round(nll_losses[0], 5),
        "nll_chosen_last12": round(float(np.mean(nll_losses[-12:])), 5),
        "margin_first": round(margins[0], 4),
        "margin_last12": round(float(np.mean(margins[-12:])), 4),
        "reward_acc_last12": round(float(np.mean(reward_accs[-12:])), 4),
        "chosen_delta_last12": round(float(np.mean(chosen_deltas[-12:])), 4),
    }


@torch.inference_mode()
def batch_generate_prompts(model, tok, prompts, *, batch_size=96, do_sample=False, temp=0.0, seed=0):
    model.eval()
    model.config.use_cache = True
    tok.padding_side = "left"

    # Sortowanie po długości dla minimalizacji left-paddingu
    encoded = [tok.encode(p, add_special_tokens=False) for p in prompts]
    order = sorted(range(len(prompts)), key=lambda i: len(encoded[i]), reverse=True)

    results = [None] * len(prompts)
    tok_in = 0
    tok_out = 0
    capped = 0
    t0 = time.monotonic()

    gen_kwargs = {
        "max_new_tokens": MAX_NEW_TOKENS,
        "pad_token_id": tok.pad_token_id,
        "eos_token_id": [151645, 151643],
        "use_cache": True,
    }
    if do_sample:
        gen_kwargs.update(dict(do_sample=True, temperature=temp, top_p=1.0, top_k=0))
    else:
        gen_kwargs.update(dict(do_sample=False, temperature=None, top_p=None, top_k=None))

    for b_idx, s in enumerate(range(0, len(order), batch_size)):
        chunk_idx = order[s : s + batch_size]
        chunk_ids = [encoded[i] for i in chunk_idx]
        max_l = max(len(x) for x in chunk_ids)
        input_ids = torch.full((len(chunk_ids), max_l), tok.pad_token_id, dtype=torch.long, device=DEVICE)
        attn = torch.zeros((len(chunk_ids), max_l), dtype=torch.long, device=DEVICE)
        for j, ids in enumerate(chunk_ids):
            L = len(ids)
            input_ids[j, max_l - L :] = torch.as_tensor(ids, dtype=torch.long, device=DEVICE)
            attn[j, max_l - L :] = 1
            tok_in += L

        if do_sample:
            b_seed = int(hashlib.sha256(f"{seed}:{b_idx}".encode()).hexdigest()[:8], 16)
            torch.manual_seed(b_seed)
            torch.cuda.manual_seed_all(b_seed)

        out = model.generate(input_ids=input_ids, attention_mask=attn, **gen_kwargs)
        gen_only = out[:, max_l:]
        for j, orig_i in enumerate(chunk_idx):
            seq = gen_only[j].tolist()
            # Odetnij na pierwszym EOS/PAD
            cut = len(seq)
            for k, tid in enumerate(seq):
                if tid in (151645, 151643):
                    cut = k
                    break
            clean = seq[:cut]
            text = tok.decode(clean, skip_special_tokens=True)
            is_cap = cut >= MAX_NEW_TOKENS
            tok_out += len(clean)
            capped += int(is_cap)
            results[orig_i] = (text, len(clean), is_cap)

    torch.cuda.synchronize()
    secs = time.monotonic() - t0
    stat = {
        "n": len(prompts),
        "batch_size": batch_size,
        "do_sample": do_sample,
        "temp": temp,
        "wall_s": round(secs, 3),
        "resp_per_s": round(len(prompts) / max(secs, 1e-6), 2),
        "tok_in": tok_in,
        "tok_out": tok_out,
        "capped": capped,
    }
    return results, stat


def eval_current_model(model, tok, data_dir: pathlib.Path, out_dir: pathlib.Path, tag: str, batch_size: int = 96):
    odp_dir = out_dir / "odpowiedzi"
    odp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Test wewnętrzny GM01 (znane 360 + nowe 180)
    for part in ("test-znane", "test-nowe"):
        out_path = odp_dir / f"{tag}.{part}.jsonl"
        if out_path.exists():
            continue
        tasks = read_jsonl(data_dir / f"{part}.zadania.jsonl")
        prompts = [format_prompt(z["sygnatura"], z["opis"], exam=False) for z in tasks]
        res, stat = batch_generate_prompts(model, tok, prompts, batch_size=batch_size, do_sample=False)
        rows = [
            {"id": z["id"], "proba": 0, "tekst": txt, "tokeny": ntok, "uciete": cap}
            for z, (txt, ntok, cap) in zip(tasks, res)
        ]
        write_jsonl_atomic(rows, out_path)
        write_json_atomic(stat | {"tag": tag, "part": part}, out_path.with_suffix(".stat.json"))
        print(f"EVAL {tag} {part}: {stat['wall_s']}s ({stat['resp_per_s']} odp/s, capped={stat['capped']})", flush=True)

    # 2. HumanEval-CS (158 zadań)
    he_out = odp_dir / f"{tag}.humaneval.jsonl"
    if not he_out.exists():
        qs = json.loads((data_dir / "humaneval" / "questions.json").read_text(encoding="utf-8"))
        prompts = [format_prompt(q["signature"], q["text"], exam=True) for q in qs]
        res, stat = batch_generate_prompts(model, tok, prompts, batch_size=batch_size, do_sample=False)
        rows = [
            {
                "id": q["id"],
                "proba": 0,
                "tekst": txt,
                "tokeny": ntok,
                "uciete": cap,
                "prompt_hash": hashlib.sha256(p.encode("utf-8")).hexdigest(),
            }
            for q, p, (txt, ntok, cap) in zip(qs, prompts, res)
        ]
        write_jsonl_atomic(rows, he_out)
        write_json_atomic(stat | {"tag": tag, "part": "humaneval"}, he_out.with_suffix(".stat.json"))
        print(f"EVAL {tag} humaneval: {stat['wall_s']}s ({stat['resp_per_s']} odp/s, capped={stat['capped']})", flush=True)


def run_smoke(args):
    model, tok, wrappers = load_model_and_tokenizer(args.model_path)
    tasks = read_jsonl(args.data_dir / "L31-pula.zadania.jsonl")[:16]
    prompts = [format_prompt(z["sygnatura"], z["opis"], exam=False) for z in tasks[:8]]

    # 1. Kontrola zgodności left-padding batch=8 vs batch=1 (model M0, greedy)
    set_lora_enabled(wrappers, False)
    r_single, s1 = batch_generate_prompts(model, tok, prompts, batch_size=1, do_sample=False)
    r_batch, s8 = batch_generate_prompts(model, tok, prompts, batch_size=8, do_sample=False)
    exact = sum(a[0] == b[0] for a, b in zip(r_single, r_batch))
    print(f"SMOKE left-padding parity: {exact}/8 exact (b1={s1['wall_s']}s, b8={s8['wall_s']}s)", flush=True)
    assert exact >= 6, f"Za duża rozbieżność batch=8 vs batch=1 ({exact}/8)!"

    # 2. Kontrola samplingu (temp=0.8)
    r_samp, ss = batch_generate_prompts(model, tok, prompts, batch_size=8, do_sample=True, temp=0.8, seed=1234)
    print(f"SMOKE sampling: {ss['wall_s']}s ({ss['resp_per_s']} odp/s), sample0 len={r_samp[0][1]}", flush=True)
    assert all(len(x[0].strip()) > 0 for x in r_samp)

    # 3. Kontrola SFT i DPO (syntetyczny test techniczny na samych wygenerowanych próbach z puli — bez testu!)
    fake_sft = []
    for z, (txt, _, _) in zip(tasks[:8], r_batch):
        fake_sft.append({"id": z["id"], "szablon": z["szablon"], "opis": z["opis"], "sygnatura": z["sygnatura"], "odpowiedz": txt})
    sft_items, _, _ = encode_sft_dataset(fake_sft, tok)
    st_sft = train_sft(model, wrappers, sft_items, steps=4, lr=SFT_LR, seed=42)
    tmp_lora = args.out_dir / "smoke_u0.safetensors"
    save_lora(wrappers, tmp_lora)
    print(f"SMOKE SFT ok: {st_sft['wall_s']}s, peak={st_sft['peak_gb']}GB, loss={st_sft['loss_first']}->{st_sft['loss_last12']}", flush=True)

    fake_dpo = []
    for z, (c_txt, _, _), (r_txt, _, _) in zip(tasks[:8], r_batch, r_samp):
        fake_dpo.append({"id": z["id"], "szablon": z["szablon"], "opis": z["opis"], "sygnatura": z["sygnatura"], "chosen": c_txt, "rejected": r_txt})
    dpo_items = encode_dpo_dataset(fake_dpo, tok)
    st_dpo = train_dpo(model, wrappers, dpo_items, steps=4, lr=DPO_LR, beta=DPO_BETA, nll_lambda=DPO_NLL_LAMBDA, seed=43, init_from=tmp_lora)
    tmp_lora.unlink(missing_ok=True)
    print(f"SMOKE DPO+NLL ok: {st_dpo['wall_s']}s, peak={st_dpo['peak_gb']}GB, margin={st_dpo['margin_first']}->{st_dpo['margin_last12']}", flush=True)
    write_json_atomic({"exact_b8_vs_b1": exact, "sft": st_sft, "dpo": st_dpo, "gpu": torch.cuda.get_device_name(0)}, args.out_dir / "smoke.stat.json")


def run_gen_teacher(args):
    model, tok, wrappers = load_model_and_tokenizer(args.model_path)
    set_lora_enabled(wrappers, False)
    proby_dir = args.out_dir / "proby_m0"
    proby_dir.mkdir(parents=True, exist_ok=True)

    for L in LINIE:
        out_path = proby_dir / f"L{L}-M0-proby.jsonl"
        if out_path.exists():
            print(f"Pomijam istniejące próby {out_path.name}", flush=True)
            continue
        tasks = read_jsonl(args.data_dir / f"L{L}-pula.zadania.jsonl")
        prompts = [format_prompt(z["sygnatura"], z["opis"], exam=False) for z in tasks]
        all_rows = []
        stats = []
        t0 = time.monotonic()
        for proba in range(4):
            seed = int(hashlib.sha256(f"gm01:L{L}:p{proba}".encode()).hexdigest()[:8], 16)
            res, st = batch_generate_prompts(model, tok, prompts, batch_size=args.batch_size, do_sample=True, temp=0.8, seed=seed)
            for z, (txt, ntok, cap) in zip(tasks, res):
                all_rows.append({"id": z["id"], "proba": proba, "tekst": txt, "tokeny": ntok, "uciete": cap})
            stats.append(st | {"proba": proba})
            print(f"TEACHER L{L} p{proba}: {st['wall_s']}s ({st['resp_per_s']} odp/s, capped={st['capped']})", flush=True)
        write_jsonl_atomic(all_rows, out_path)
        write_json_atomic({"linie": L, "total_wall_s": round(time.monotonic() - t0, 2), "proby": stats}, out_path.with_suffix(".stat.json"))


def run_eval_base(args):
    model, tok, wrappers = load_model_and_tokenizer(args.model_path)
    set_lora_enabled(wrappers, False)
    eval_current_model(model, tok, args.data_dir, args.out_dir, "M0", batch_size=args.batch_size)


def run_train_and_eval(args):
    model, tok, wrappers = load_model_and_tokenizer(args.model_path)
    zbiory_dir = args.zbiory_dir
    adapt_dir = args.out_dir / "adaptery"
    stat_dir = args.out_dir / "trening"
    adapt_dir.mkdir(parents=True, exist_ok=True)
    stat_dir.mkdir(parents=True, exist_ok=True)

    # Wczytaj i zweryfikuj wszystkie zbiory przed startem (kontrola przecieku)
    zbiory = {}
    k_tok_map = {}
    for L in LINIE:
        zbiory[L] = {}
        for nazwa in ("U0", "W_m0", "W_all"):
            rows = read_jsonl(zbiory_dir / f"L{L}-{nazwa}.dane.jsonl")
            verify_no_leakage(rows, args.data_dir)
            items, p_toks, r_toks = encode_sft_dataset(rows, tok)
            zbiory[L][nazwa] = {"items": items, "mean_p": float(np.mean(p_toks)), "mean_r": float(np.mean(r_toks)), "n": len(rows)}
        dpo_rows = read_jsonl(zbiory_dir / f"L{L}-DPO.pary.jsonl")
        verify_no_leakage(dpo_rows, args.data_dir)
        zbiory[L]["DPO"] = encode_dpo_dataset(dpo_rows, tok)

        # Wyznacz dokładnie liczbę kroków W_m0_tok, aby łączna liczba tokenów straty równała się U0
        ratio = zbiory[L]["U0"]["mean_r"] / zbiory[L]["W_m0"]["mean_r"]
        k_tok = max(SFT_STEPS, int(round(SFT_STEPS * ratio)))
        k_tok_map[L] = k_tok
        print(
            f"L{L}: U0(n={zbiory[L]['U0']['n']}, mean_r={zbiory[L]['U0']['mean_r']:.2f}), "
            f"W_m0(mean_r={zbiory[L]['W_m0']['mean_r']:.2f}) -> W_m0_tok steps={k_tok} (ratio={ratio:.3f}), "
            f"W_all(n={zbiory[L]['W_all']['n']}), DPO(pairs={len(zbiory[L]['DPO'])})",
            flush=True,
        )

    write_json_atomic({"k_tok_map": k_tok_map}, stat_dir / "plan_krokow.json")

    # 1. Część A (GM01-A): 3 linie × 3 powtórzenia × 4 warianty = 36 modeli
    for r in POWTORZENIA:
        for L in LINIE:
            base_seed = 11000 + L * 10 + r
            order = list(np.random.default_rng(base_seed + 500).permutation(WARIANTY_A))
            for idx_w, arm in enumerate(order):
                tag = f"L{L}-{arm}-r{r}"
                lora_path = adapt_dir / f"{tag}.safetensors"
                stat_path = stat_dir / f"{tag}.stat.json"
                if stat_path.exists() and lora_path.exists():
                    load_lora(wrappers, lora_path)
                    set_lora_enabled(wrappers, True)
                    eval_current_model(model, tok, args.data_dir, args.out_dir, tag, batch_size=args.batch_size)
                    continue

                src_key = "W_m0" if arm == "W_m0_tok" else arm
                steps = k_tok_map[L] if arm == "W_m0_tok" else SFT_STEPS
                # Wspólne ziarno inicjalizacji LoRA w ramach tego samego (L, r), różny harmonogram tylko przez dane/kroki
                st = train_sft(model, wrappers, zbiory[L][src_key]["items"], steps=steps, lr=SFT_LR, seed=base_seed)
                sha = save_lora(wrappers, lora_path)
                st.update({"tag": tag, "linie": L, "arm": arm, "rep": r, "lora_sha256": sha})
                write_json_atomic(st, stat_path)
                print(
                    f"TRAIN {tag}: {st['wall_s']}s, steps={steps}, tok_lab={st['n_labels']}, "
                    f"loss={st['loss_first']}->{st['loss_last12']}",
                    flush=True,
                )
                eval_current_model(model, tok, args.data_dir, args.out_dir, tag, batch_size=args.batch_size)

    # 2. Część B (GM01-B): 3 linie × 3 powtórzenia × 3 warianty = 27 modeli (startują dokładnie z wag U0)
    for r in POWTORZENIA:
        for L in LINIE:
            base_seed = 11000 + L * 10 + r
            u0_tag = f"L{L}-U0-r{r}"
            u0_lora = adapt_dir / f"{u0_tag}.safetensors"
            u0_stat = json.loads((stat_dir / f"{u0_tag}.stat.json").read_text(encoding="utf-8"))
            assert sha256_file(u0_lora) == u0_stat["lora_sha256"]

            for offset, arm in enumerate(WARIANTY_B, 1):
                tag = f"L{L}-{arm}-r{r}"
                lora_path = adapt_dir / f"{tag}.safetensors"
                stat_path = stat_dir / f"{tag}.stat.json"
                if stat_path.exists() and lora_path.exists():
                    load_lora(wrappers, lora_path)
                    set_lora_enabled(wrappers, True)
                    eval_current_model(model, tok, args.data_dir, args.out_dir, tag, batch_size=args.batch_size)
                    continue

                b_seed = base_seed + 2000 + offset * 100
                if arm == "U0_sft2":
                    st = train_sft(
                        model, wrappers, zbiory[L]["U0"]["items"],
                        steps=DPO_STEPS, lr=DPO_LR, seed=b_seed, init_from=u0_lora
                    )
                elif arm == "U0_dpo":
                    st = train_dpo(
                        model, wrappers, zbiory[L]["DPO"],
                        steps=DPO_STEPS, lr=DPO_LR, beta=DPO_BETA, nll_lambda=0.0,
                        seed=b_seed, init_from=u0_lora
                    )
                elif arm == "U0_dpo_nll":
                    st = train_dpo(
                        model, wrappers, zbiory[L]["DPO"],
                        steps=DPO_STEPS, lr=DPO_LR, beta=DPO_BETA, nll_lambda=DPO_NLL_LAMBDA,
                        seed=b_seed, init_from=u0_lora
                    )
                else:
                    raise ValueError(arm)

                assert st["start_hash"] == u0_stat["end_hash"], f"{tag}: niespójny stan początkowy z {u0_tag}!"
                sha = save_lora(wrappers, lora_path)
                st.update({"tag": tag, "linie": L, "arm": arm, "rep": r, "init_tag": u0_tag, "lora_sha256": sha})
                write_json_atomic(st, stat_path)
                print(
                    f"TRAIN {tag}: {st['wall_s']}s, loss={st['loss_first']}->{st['loss_last12']}"
                    + (f", margin={st['margin_first']}->{st['margin_last12']}, acc={st['reward_acc_last12']}" if "margin_last12" in st else ""),
                    flush=True,
                )
                eval_current_model(model, tok, args.data_dir, args.out_dir, tag, batch_size=args.batch_size)

    print("WSZYSTKIE TRENINGI I GENERACJE GM01 ZAKOŃCZONE!", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["smoke", "gen-teacher", "eval-base", "train-and-eval"])
    ap.add_argument("--data-dir", type=pathlib.Path, required=True)
    ap.add_argument("--zbiory-dir", type=pathlib.Path)
    ap.add_argument("--out-dir", type=pathlib.Path, required=True)
    ap.add_argument("--model-path", default=MODEL_ID)
    ap.add_argument("--batch-size", type=int, default=64)
    args = ap.parse_args()

    assert torch.cuda.is_available() and torch.cuda.is_bf16_supported()
    torch.backends.cuda.matmul.allow_tf32 = True
    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.cmd == "smoke":
        run_smoke(args)
    elif args.cmd == "gen-teacher":
        run_gen_teacher(args)
    elif args.cmd == "eval-base":
        run_eval_base(args)
    elif args.cmd == "train-and-eval":
        assert args.zbiory_dir is not None
        run_train_and_eval(args)


if __name__ == "__main__":
    main()
