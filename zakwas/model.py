#!/usr/bin/env python3
"""Mały model na Macu (MLX): odpowiadanie na zadania i trening LoRA na modelu 4-bitowym.

    model.py odpowiadaj --model M [--adapter KATALOG] --zadania Z.jsonl --out ODP.jsonl
                        [--proby 1] [--temp 0.0] [--ziarno 0] [--polecenie wynik|rozumowanie|kroki|kod]
    model.py trenuj     --model M --dane D.jsonl --adapter KATALOG --kroki 300 --wsad 8 [--ziarno 0]
                        [--polecenie wynik|rozumowanie|kroki|kod]
    model.py dlugosci   --model M --dane D.jsonl --polecenie kroki [--max-tokenow N]   (sam tokenizer)

Zadania: {"id", "kod"}. Dane treningowe: {"id", "kod", "odpowiedz"}. Odpowiedzi: {"id", "proba", "tekst"}.
W trybie „kroki” zadania i dane mają też pole „zmienne” (nazwy zmiennych śladu, z wzorzec.py --slad).
W trybie „kod” (od E03) zadanie to {"id", "opis", "sygnatura"}: model pisze metodę, a nie przewiduje wynik.
Tekst, na którym model się uczy, to dokładnie tekst promptu z odpowiadania + odpowiedź + znacznik końca,
więc format treningu i odpowiadania jest ten sam z konstrukcji.
"""
import argparse
import json
import os
import random
import pathlib
import time

import mlx.core as mx
import mlx.optimizers as optim
import numpy as np
from mlx_lm import load
from mlx_lm.generate import batch_generate
from mlx_lm.sample_utils import make_sampler
from mlx_lm.tuner.callbacks import TrainingCallback
from mlx_lm.tuner.datasets import CacheDataset
from mlx_lm.tuner.trainer import TrainingArgs, train
from mlx_lm.tuner.utils import linear_to_lora_layers

POLECENIA = {
    # tryb z E00: sam wynik
    "wynik": (
        "What does this C# program print? It is a top-level program with implicit usings "
        "(System, System.Linq, System.Collections.Generic). Reply with the exact output only, "
        "no explanation.\n\n```csharp\n{kod}\n```"
    ),
    # tryb od E00b: krótki tok liczenia, a na końcu linia OUTPUT
    "rozumowanie": (
        "What does this C# program print? It is a top-level program with implicit usings "
        "(System, System.Linq, System.Collections.Generic). Work through it step by step, briefly. "
        "Then finish with one last line in exactly this form:\nOUTPUT: <the exact output>"
        "\n\n```csharp\n{kod}\n```"
    ),
    # tryb od E02: ślad pętli w postaci sprawdzalnej programem, a na końcu linia OUTPUT
    "kroki": (
        "What does this C# program print?\n\n"
        "Trace the loop. After each completed pass through the body of the innermost loop, write one line "
        "with the values of these variables at that moment: {zmienne}. "
        "Use exactly this form, one pass per line, and write nothing else:\n{wzor}\n"
        "Then finish with one last line in exactly this form:\nOUTPUT: <the exact output>"
        "\n\n```csharp\n{kod}\n```"
    ),
    # tryb od E03: model pisze metodę C# według opisu; sprawdzają ją ukryte testy (sprawdz.py na R620)
    "kod": (
        "Write a C# method with exactly this signature:\n\n{sygnatura}\n\n{opis}\n\n"
        "Reply with the method only, in a single ```csharp code block. Do not add a class, a Main method, "
        "using directives or any explanation. System, System.Linq, System.Collections.Generic and System.Text "
        "are already imported."
    ),
}
MAX_TOKENOW = {"wynik": 32, "rozumowanie": 320, "kroki": 200, "kod": 320}
MAX_DLUGOSC = 1024  # najdłuższy przykład treningowy w tokenach (prompt + odpowiedź)
LORA = {"rank": 8, "dropout": 0.0, "scale": 20.0}


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return [json.loads(linia) for linia in f if linia.strip()]


def polecenie(zadanie, tryb):
    if tryb == "kroki":
        zm = zadanie["zmienne"]
        return POLECENIA[tryb].format(kod=zadanie["kod"], zmienne=", ".join(zm), wzor=" ".join(f"{z}=<value>" for z in zm))
    if tryb == "kod":
        return POLECENIA[tryb].format(sygnatura=zadanie["sygnatura"], opis=zadanie["opis"])
    return POLECENIA[tryb].format(kod=zadanie["kod"])


def tekst_promptu(tokenizer, zadanie, tryb):
    return tokenizer.apply_chat_template(
        [{"role": "user", "content": polecenie(zadanie, tryb)}],
        add_generation_prompt=True,
        tokenize=False,
        enable_thinking=False,
    )


def tokeny(tokenizer, tekst):
    return tokenizer.encode(tekst, add_special_tokens=False)


def odpowiadaj(args):
    t0 = time.perf_counter()
    model, tokenizer = load(args.model, adapter_path=args.adapter)
    t_wczytanie = time.perf_counter() - t0
    zadania = wczytaj(args.zadania)
    prompty = [tokeny(tokenizer, tekst_promptu(tokenizer, z, args.tryb_odp)) for z in zadania]
    max_tokenow = args.max_tokenow or MAX_TOKENOW[args.tryb_odp]
    sampler = make_sampler(temp=args.temp) if args.temp > 0 else None
    mx.random.seed(args.ziarno)
    mx.reset_peak_memory()

    t0 = time.perf_counter()
    tok_prompt = tok_gen = uciete = 0
    # Piszemy do pliku tymczasowego, żeby przerwany przebieg nie zostawił niepełnego wyniku.
    with open(args.out + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        for proba in range(args.proby):
            for start in range(0, len(zadania), args.porcja):
                wynik = batch_generate(
                    model,
                    tokenizer,
                    prompty[start:start + args.porcja],
                    max_tokens=max_tokenow,
                    sampler=sampler,
                    completion_batch_size=args.wsad,
                    prefill_batch_size=args.wsad,
                    return_token_ids=True,
                )
                # Pamięć podręczna promptów rośnie z rozmiarem porcji (u modeli z szerokim KV do kilku GB),
                # więc porcje są małe, a bufor zwalniamy po każdej.
                mx.clear_cache()
                tok_prompt += wynik.stats.prompt_tokens
                tok_gen += wynik.stats.generation_tokens
                # Lista tokenów nie zawiera znacznika końca, więc pełna długość oznacza ucięcie limitem.
                for z, tekst, ids in zip(zadania[start:start + args.porcja], wynik.texts, wynik.token_ids):
                    uciete += len(ids) >= max_tokenow
                    f.write(json.dumps({"id": z["id"], "proba": proba, "tekst": tekst, "tokeny": len(ids),
                                        "uciete": len(ids) >= max_tokenow}, ensure_ascii=False) + "\n")
    os.replace(args.out + ".tmp", args.out)
    czas = time.perf_counter() - t0
    stat = {
        "tryb": "odpowiadaj", "polecenie": args.tryb_odp, "max_tokenow": max_tokenow,
        "model": args.model, "adapter": args.adapter, "zadan": len(zadania),
        "proby": args.proby, "temp": args.temp, "ziarno": args.ziarno,
        "czas_wczytania_s": round(t_wczytanie, 1), "czas_s": round(czas, 1),
        "odpowiedzi_na_s": round(len(zadania) * args.proby / czas, 2),
        "tokeny_promptu": tok_prompt, "tokeny_wygenerowane": tok_gen, "uciete_limitem": uciete,
        "szczyt_pamieci_gb": round(mx.get_peak_memory() / 1e9, 2),
    }
    zapisz_stat(args.out + ".stat.json", stat)


def zapisz_stat(sciezka, stat):
    """Pomiar idzie na wyjście (log) i do pliku obok wyniku, żeby budżet dało się sprawdzić po przebiegu."""
    print("STAT " + json.dumps(stat, ensure_ascii=False))
    with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
        json.dump(stat, f, ensure_ascii=False, indent=1)


class Zbior:
    """Przykład = prompt + odpowiedź + znacznik końca; strata liczona od końca promptu."""

    def __init__(self, dane, tokenizer, tryb):
        self._dane = dane
        self.tokenizer = tokenizer
        self.tryb = tryb
        self.koniec = tokeny(tokenizer, tokenizer.eos_token)
        # Znacznik końca musi być jednym tokenem, na którym zatrzymuje się generowanie.
        assert len(self.koniec) == 1 and self.koniec[0] in tokenizer.eos_token_ids, self.koniec

    def process(self, d):
        prompt = tokeny(self.tokenizer, tekst_promptu(self.tokenizer, d, self.tryb))
        odpowiedz = tokeny(self.tokenizer, d["odpowiedz"])
        return (prompt + odpowiedz + self.koniec, len(prompt))

    def __getitem__(self, i):
        return self._dane[i]

    def __len__(self):
        return len(self._dane)


class Raport(TrainingCallback):
    def __init__(self):
        self.wpisy = []

    def on_train_loss_report(self, info):
        self.wpisy.append({k: (v.item() if hasattr(v, "item") else v) for k, v in info.items()})
        w = self.wpisy[-1]
        print(f"krok {w['iteration']}: strata {w['train_loss']:.4f}, {w['iterations_per_second']:.2f} kroku/s", flush=True)


def trenuj(args):
    t0 = time.perf_counter()
    model, tokenizer = load(args.model)
    dane = wczytaj(args.dane)
    if len(dane) < args.wsad:
        raise SystemExit(f"za mało danych treningowych: {len(dane)}")
    # Ziarno przed utworzeniem warstw LoRA: ich początkowe wagi są losowane.
    random.seed(args.ziarno)
    np.random.seed(args.ziarno)
    mx.random.seed(args.ziarno)
    model.freeze()
    warstwy = len(model.layers)
    linear_to_lora_layers(model, warstwy, LORA)

    katalog = pathlib.Path(args.adapter)
    katalog.mkdir(parents=True, exist_ok=True)
    with open(katalog / "adapter_config.json", "w", encoding="utf-8") as f:
        json.dump({"fine_tune_type": "lora", "num_layers": warstwy, "lora_parameters": LORA}, f, indent=1)

    zbior = Zbior(dane, tokenizer, args.tryb_odp)
    wszystkie = [zbior.process(d) for d in dane]
    # Pętla treningu po cichu ucina dłuższe przykłady, więc wolimy stanąć niż uczyć na uciętych.
    najdluzszy = max(len(t) for t, _ in wszystkie)
    if najdluzszy > MAX_DLUGOSC:
        raise SystemExit(f"przykład ma {najdluzszy} tokenów, limit treningu to {MAX_DLUGOSC}")
    tokeny_wejscia = sum(len(t) for t, _ in wszystkie) / len(wszystkie)
    tokeny_odpowiedzi = sum(len(t) - o for t, o in wszystkie) / len(wszystkie)

    mx.reset_peak_memory()
    raport = Raport()
    t1 = time.perf_counter()
    train(
        model,
        optim.Adam(learning_rate=args.lr),
        CacheDataset(zbior),
        val_dataset=None,
        args=TrainingArgs(
            batch_size=args.wsad,
            iters=args.kroki,
            steps_per_report=max(1, args.kroki // 10),
            # Punkty pośrednie trafiają do katalogu adaptera jako <krok>_adapters.safetensors.
            steps_per_save=args.zapisuj_co or 10 ** 9,
            max_seq_length=MAX_DLUGOSC,
            grad_checkpoint=args.punkty_kontrolne,
            adapter_file=str(katalog / "adapters.safetensors"),
        ),
        training_callback=raport,
    )
    czas = time.perf_counter() - t1
    stat = {
        "tryb": "trenuj", "polecenie": args.tryb_odp, "model": args.model, "adapter": args.adapter, "przykladow": len(dane),
        "kroki": args.kroki, "wsad": args.wsad, "zapisuj_co": args.zapisuj_co, "punkty_kontrolne": args.punkty_kontrolne, "lr": args.lr, "ziarno": args.ziarno, "lora": LORA, "warstwy": warstwy,
        "najdluzszy_przyklad": najdluzszy, "sr_tokenow_przykladu": round(tokeny_wejscia, 1), "sr_tokenow_odpowiedzi": round(tokeny_odpowiedzi, 2),
        "tokeny_przetworzone": round(tokeny_wejscia * args.kroki * args.wsad),
        # Tokeny, na których liczona była strata (same odpowiedzi), zliczone przez pętlę treningu.
        "tokeny_straty": raport.wpisy[-1].get("trained_tokens") if raport.wpisy else None,
        "epoki": round(args.kroki * args.wsad / len(dane), 2),
        "czas_wczytania_s": round(t1 - t0, 1), "czas_s": round(czas, 1),
        "kroki_na_s": round(args.kroki / czas, 2),
        "strata_pierwsza": raport.wpisy[0]["train_loss"] if raport.wpisy else None,
        "strata_ostatnia": raport.wpisy[-1]["train_loss"] if raport.wpisy else None,
        "szczyt_pamieci_gb": round(mx.get_peak_memory() / 1e9, 2),
        "krzywa_straty": [[w["iteration"], round(w["train_loss"], 4)] for w in raport.wpisy],
    }
    zapisz_stat(str(katalog / "stat.json"), stat)


def dlugosci(args):
    """Długości przykładów w tokenach, bez wczytywania wag (sprawdzenie limitu przed przebiegiem)."""
    from mlx_lm.utils import load_tokenizer
    tokenizer = load_tokenizer(args.model)
    dane = wczytaj(args.dane)
    odp = sorted(len(tokeny(tokenizer, d["odpowiedz"])) + 1 for d in dane)
    prompt = sorted(len(tokeny(tokenizer, tekst_promptu(tokenizer, d, args.tryb_odp))) for d in dane)
    limit = args.max_tokenow or MAX_TOKENOW[args.tryb_odp]
    print(json.dumps({
        "przykladow": len(dane), "limit_odpowiedzi": limit,
        "odpowiedz_max": odp[-1], "odpowiedz_srednio": round(sum(odp) / len(odp), 1),
        "prompt_max": prompt[-1], "prompt_srednio": round(sum(prompt) / len(prompt), 1),
    }))
    if odp[-1] >= limit:
        raise SystemExit("najdłuższa odpowiedź wzorcowa nie mieści się w limicie odpowiedzi")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="tryb", required=True)

    d = sub.add_parser("dlugosci")
    d.add_argument("--model", required=True)
    d.add_argument("--dane", required=True)
    d.add_argument("--polecenie", dest="tryb_odp", choices=sorted(POLECENIA), default="kroki")
    d.add_argument("--max-tokenow", type=int, default=0, help="0 = wartość domyślna dla trybu")
    d.set_defaults(f=dlugosci)

    o = sub.add_parser("odpowiadaj")
    o.add_argument("--model", required=True)
    o.add_argument("--adapter")
    o.add_argument("--zadania", required=True)
    o.add_argument("--out", required=True)
    o.add_argument("--proby", type=int, default=1)
    o.add_argument("--temp", type=float, default=0.0)
    o.add_argument("--ziarno", type=int, default=0)
    o.add_argument("--max-tokenow", type=int, default=0, help="0 = wartość domyślna dla trybu")
    o.add_argument("--polecenie", dest="tryb_odp", choices=sorted(POLECENIA), default="wynik")
    o.add_argument("--wsad", type=int, default=32)
    o.add_argument("--porcja", type=int, default=64)
    o.set_defaults(f=odpowiadaj)

    t = sub.add_parser("trenuj")
    t.add_argument("--model", required=True)
    t.add_argument("--dane", required=True)
    t.add_argument("--adapter", required=True)
    t.add_argument("--kroki", type=int, required=True)
    t.add_argument("--wsad", type=int, default=8)
    t.add_argument("--lr", type=float, default=1e-4)
    t.add_argument("--ziarno", type=int, default=0)
    t.add_argument("--polecenie", dest="tryb_odp", choices=sorted(POLECENIA), default="wynik")
    t.add_argument("--zapisuj-co", type=int, default=0, help="zapisuj adapter co tyle kroków (0 = tylko na końcu)")
    t.add_argument("--punkty-kontrolne", action="store_true",
                   help="licz gradient z punktami kontrolnymi (mniej pamięci przy długich przykładach, wolniej)")
    t.set_defaults(f=trenuj)

    args = ap.parse_args()
    args.f(args)


if __name__ == "__main__":
    main()
