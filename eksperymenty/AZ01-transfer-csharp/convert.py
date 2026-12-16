"""Repack the affine 4-bit MLX Qwen2 tensors and MLX linear adapters for CPU evaluation.
Run in the disposable evaluation workspace. Nothing is re-trained.
"""
from pathlib import Path
import hashlib
import json
import re
import struct
import subprocess
import sys

import gguf
import numpy as np

MODELS = {
    "1.5B": ("b3252a2f97102b1fb1571fec2c9b27219a8536be", "daeab4764fb420d161721791cf2e509e2de81a7af4223646e7bed2bf82c57b58"),
    "3B": ("3dd939c621c08e5753d5b89f35a2642cd83b98ca", "d448aef7ea541ec604ec05f6aef13b80a0017c6cc7acb9261a005e0358995db9"),
}
MAP = {
    "input_layernorm": "attn_norm", "post_attention_layernorm": "ffn_norm",
    "self_attn.q_proj": "attn_q", "self_attn.k_proj": "attn_k", "self_attn.v_proj": "attn_v",
    "self_attn.o_proj": "attn_output", "mlp.gate_proj": "ffn_gate", "mlp.up_proj": "ffn_up",
    "mlp.down_proj": "ffn_down",
}


def tensor_name(name):
    if name == "model.embed_tokens.weight":
        return "token_embd.weight"
    if name == "model.norm.weight":
        return "output_norm.weight"
    idx, layer, kind = re.fullmatch(r"model\.layers\.(\d+)\.(.+)\.(weight|bias)", name).groups()
    return f"blk.{idx}.{MAP[layer]}.{kind}"


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_tensors(path):
    with open(path, "rb") as f:
        n, = struct.unpack("<Q", f.read(8))
        assert n < 8_000_000
        meta = json.loads(f.read(n))
    types = {"F16": "<f2", "F32": "<f4", "U32": "<u4"}
    mapped = np.memmap(path, mode="r", dtype="u1")
    out = {}
    for key, desc in meta.items():
        if key == "__metadata__":
            continue
        a, b = desc["data_offsets"]
        out[key] = mapped[8+n+a:8+n+b].view(types[desc["dtype"]]).reshape(desc["shape"])
    return out


def q41(weight, scales, biases):
    # MLX: 8 nibbles per uint32, low first. GGML Q4_1: two halves of 16 packed per byte.
    # Split each group of 64 into two groups of 32 with unchanged fp16 scale and bias.
    assert weight.dtype == np.uint32 and scales.dtype == biases.dtype == np.float16
    assert weight.shape == (scales.shape[0], 8 * scales.shape[1]) and scales.shape == biases.shape
    out = np.empty((len(weight), scales.shape[1]*2, 20), dtype=np.uint8)
    for begin in range(0, len(weight), 512):
        sl = slice(begin, begin + 512)
        data = weight[sl].view(np.uint8).reshape(-1, 16)
        lo, hi = data[:, :8], data[:, 8:]
        blocks = out[sl].reshape(-1, 20)
        blocks[:, :2] = np.repeat(scales[sl].reshape(-1, 1).view(np.uint8), 2, axis=0)
        blocks[:, 2:4] = np.repeat(biases[sl].reshape(-1, 1).view(np.uint8), 2, axis=0)
        blocks[:, 4::2] = (lo & 15) | (hi << 4)
        blocks[:, 5::2] = (lo >> 4) | (hi & 240)
        # Full round trip of bit patterns. Independent numeric check on one row per chunk.
        assert np.array_equal((blocks[:, 4::2] & 15) | (blocks[:, 5::2] << 4), lo)
        assert np.array_equal((blocks[:, 4::2] >> 4) | (blocks[:, 5::2] & 240), hi)
        assert np.array_equal(blocks[:, :2].copy().view(np.float16).reshape(-1, 2),
                              np.repeat(scales[sl].reshape(-1, 1), 2, axis=1))
        assert np.array_equal(blocks[:, 2:4].copy().view(np.float16).reshape(-1, 2),
                              np.repeat(biases[sl].reshape(-1, 1), 2, axis=1))
        row = ((weight[begin, :, None] >> (4*np.arange(8, dtype=np.uint32))) & 15).astype("f4")
        ref = row.reshape(-1, 64)*scales[begin, :, None] + biases[begin, :, None]
        got = gguf.dequantize(out[begin].reshape(1,-1), gguf.GGMLQuantizationType.Q4_1)
        assert np.array_equal(ref.ravel(), got.ravel())
    return out.reshape(len(weight), -1)


def vocab(w, folder, count):
    vocab = json.loads((folder/"vocab.json").read_text())
    tok_config = json.loads((folder/"tokenizer_config.json").read_text())
    words = [f"[PAD{i}]" for i in range(count)]
    types = [gguf.TokenType.UNUSED] * count
    for word, idx in vocab.items():
        words[idx], types[idx] = word, gguf.TokenType.NORMAL
    for s, attrs in tok_config["added_tokens_decoder"].items():
        idx = int(s)
        words[idx] = attrs["content"]
        types[idx] = gguf.TokenType.CONTROL if attrs["special"] else gguf.TokenType.USER_DEFINED
    assert words[151645] == "<|im_end|>" and words[151644] == "<|im_start|>"
    merges = [m for m in (folder/"merges.txt").read_text().splitlines() if m and not m.startswith("#version:")]
    w.add_tokenizer_model("gpt2")
    w.add_tokenizer_pre("qwen2")
    w.add_token_list(words)
    w.add_token_types([int(t) for t in types])
    w.add_token_merges(merges)
    w.add_bos_token_id(151643)
    w.add_eos_token_id(151645)
    w.add_add_bos_token(False)
    w.add_add_eos_token(False)


def finish(w, out):
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()
    Path(str(out)+".part").replace(out)
    print(f"{digest(out)}  {out}", flush=True)


def base(size):
    rev, sha = MODELS[size]
    folder = Path("hf")/size
    folder.mkdir(exist_ok=True, parents=True)
    file = folder/"model.safetensors"
    for filename in ["config.json","vocab.json","tokenizer_config.json","tokenizer.json","merges.txt","model.safetensors"]:
        target = folder/filename
        if not target.is_file():
            url = f"https://huggingface.co/mlx-community/Qwen2.5-Coder-{size}-Instruct-4bit/resolve/{rev}/{filename}"
            tmp = str(target)+".tmp"
            subprocess.run(["curl","-fsSL","--retry","3","--max-time","300",url,"-o",tmp],check=True)
            Path(tmp).replace(target)
    assert digest(file) == sha
    c = json.loads((folder/"config.json").read_text())
    assert c["tie_word_embeddings"] and c["model_type"] == "qwen2"
    assert c["quantization"]["bits"] == 4 and c["quantization"]["group_size"] == 64
    out = Path("weights")/(size+".gguf")
    w = gguf.GGUFWriter(str(out)+".part","qwen2")
    w.add_name("Qwen2.5-Coder-"+size+"-Instruct MLX 4-bit regrouped")
    w.add_context_length(c["max_position_embeddings"])
    w.add_embedding_length(c["hidden_size"])
    w.add_feed_forward_length(c["intermediate_size"])
    w.add_block_count(c["num_hidden_layers"])
    w.add_head_count(c["num_attention_heads"])
    w.add_head_count_kv(c["num_key_value_heads"])
    w.add_rope_freq_base(float(c["rope_theta"]))
    w.add_layer_norm_rms_eps(float(c["rms_norm_eps"]))
    w.add_quantization_version(2)
    w.add_file_type(3)  # MOSTLY_Q4_1
    vocab(w, folder, c["vocab_size"])
    t = read_tensors(file)
    n = 0
    for key in sorted(t):
        if key.endswith((".scales",".biases")):
            continue
        if t[key].dtype == np.uint32:
            prefix = key.removesuffix(".weight")
            data = q41(t[key], t[prefix+".scales"], t[prefix+".biases"])
            w.add_tensor(tensor_name(key), data, raw_dtype=gguf.GGMLQuantizationType.Q4_1)
            n += 1
        else:
            assert t[key].ndim == 1
            w.add_tensor(tensor_name(key),t[key].astype(np.float32))
    assert n == 7*c["num_hidden_layers"]+1
    finish(w, out)
    saved=gguf.GGUFReader(out)
    info={v.name:tuple(reversed(v.shape.tolist())) for v in saved.tensors}
    for key,val in t.items():
        if key.endswith((".scales",".biases")):
            continue
        shape=(len(val),val.shape[1]*8) if val.dtype==np.uint32 else val.shape
        assert info[tensor_name(key)]==shape,(key,shape,info[tensor_name(key)])


def adapter(folder):
    config = json.loads((folder/"adapter_config.json").read_text())
    p = config["lora_parameters"]
    assert p["rank"] == 8 and p["scale"] == 20.0 and config["num_layers"] == 28
    z = folder.parent.name.split("-")[-1]
    out = Path("weights")/(folder.name+"-"+z+".gguf")
    w = gguf.GGUFWriter(str(out)+".part", "qwen2")
    w.add_type(gguf.GGUFType.ADAPTER)
    w.add_string(gguf.Keys.Adapter.TYPE, "lora")
    w.add_float32(gguf.Keys.Adapter.LORA_ALPHA, p["rank"] * p["scale"])
    t = read_tensors(folder/"adapters.safetensors")
    assert len(t) == 28*7*2
    for key, x in sorted(t.items()):
        prefix, ab = key.rsplit(".",1)
        assert ab in ("lora_a","lora_b") and x.dtype == np.float32
        assert x.shape[1 if ab == "lora_a" else 0] == p["rank"] and np.isfinite(x).all()
        w.add_tensor(tensor_name(prefix+".weight")+"."+ab, np.ascontiguousarray(x.T))
    finish(w, out)
    saved = gguf.GGUFReader(out)
    back = {item.name:item.data for item in saved.tensors}
    assert len(back) == len(t)
    for key, x in t.items():
        prefix, ab = key.rsplit(".",1)
        assert np.array_equal(x, back[tensor_name(prefix+".weight")+"."+ab].T)


if __name__ == "__main__":
    Path("weights").mkdir(exist_ok=True)
    if sys.argv[1] == "adapters":
        dirs = sorted(Path("adaptery").glob("e*-z*/*/adapter_config.json"))
        assert len(dirs) == 15
        for path in dirs:
            adapter(path.parent)
    else:
        base(sys.argv[1])
