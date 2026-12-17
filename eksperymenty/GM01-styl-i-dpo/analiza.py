#!/usr/bin/env python3
"""GM01: Analiza statystyczna i rozstrzygnięcia zgodne z zamrożoną kartą eksperymentu.

Użycie:
    python3 analiza.py --wyniki-dir /mnt/ssd/zakwas/wyniki/GM01 --out-json podsumowanie.json
"""
import argparse
import collections
import csv
import json
import pathlib
import numpy as np

LINIE = [31, 32, 33]
WARIANTY = ["M0", "U0", "W_m0", "W_m0_tok", "W_all", "U0_sft2", "U0_dpo", "U0_dpo_nll"]
BOOT_N = 10_000
BOOT_SEED = 20261217


def load_csv(path: pathlib.Path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rozstrzygnij(line_diffs, ci_lo, ci_hi):
    mean = float(np.mean(line_diffs))
    sd = float(np.std(line_diffs, ddof=1))
    all_pos = all(d > 0 for d in line_diffs)
    all_neg = all(d < 0 for d in line_diffs)
    if mean >= 3.0 and all_pos and mean > sd and ci_lo > 0:
        return "WYKAZANA PRZEWAGA (+)"
    if mean <= -3.0 and all_neg and abs(mean) > sd and ci_hi < 0:
        return "WYKAZANY SPADEK (-)"
    if (all_pos and ci_lo > 0) or (all_neg and ci_hi < 0):
        return "brak wykazanej różnicy (mały efekt poniżej progu 3 p.p.)"
    return "brak wykazanej różnicy"


def analyze_internal(rows):
    # Grupuj: (wariant, linia, czesc, szablon) -> lista 0/1 (uśrednione po 3 powtórzeniach na zadanie!)
    # Najpierw uśrednij powtórzenia dla (wariant, linia, id)
    per_task = collections.defaultdict(list)
    meta = {}
    verdict_counts = collections.defaultdict(collections.Counter)
    token_lens = collections.defaultdict(list)

    for r in rows:
        w = r["wariant"]
        L = int(r["linia"])
        zid = r["id"]
        per_task[(w, L, zid)].append(int(r["zaliczone"]))
        meta[zid] = (r["czesc"], r["szablon"])
        verdict_counts[(w, r["czesc"])][r["werdykt"]] += 1
        token_lens[(w, r["czesc"])].append(int(r["tokeny"]))

    # Mapuj szablony na listy id zadań
    szab_znane = collections.defaultdict(list)
    szab_nowe = collections.defaultdict(list)
    for zid, (cz, sz) in meta.items():
        if cz == "test-znane":
            szab_znane[sz].append(zid)
        else:
            szab_nowe[sz].append(zid)
    znane_keys = sorted(szab_znane.keys())
    nowe_keys = sorted(szab_nowe.keys())
    assert len(znane_keys) == 27 and len(nowe_keys) == 9

    def scores_by_template(arm, L, szab_dict, keys):
        key_L = 0 if arm == "M0" else L
        sums, counts = [], []
        for sz in keys:
            zids = szab_dict[sz]
            s = sum(float(np.mean(per_task[(arm, key_L, z)])) for z in zids)
            sums.append(100.0 * s)
            counts.append(len(zids))
        return np.array(sums, dtype=np.float64), np.array(counts, dtype=np.float64)

    # Podsumowanie trafności każdego wariantu (średnia z 3 linii, dokładnie po zadaniach)
    summary = {}
    for arm in WARIANTY:
        if arm == "M0":
            zs, zc = scores_by_template("M0", 0, szab_znane, znane_keys)
            ns, nc = scores_by_template("M0", 0, szab_nowe, nowe_keys)
            z_sc = float(zs.sum() / zc.sum())
            n_sc = float(ns.sum() / nc.sum())
            summary[arm] = {
                "znane": round(z_sc, 2), "nowe": round(n_sc, 2),
                "caly": round((2 * z_sc + n_sc) / 3.0, 2),
                "per_linia_caly": [round((2 * z_sc + n_sc) / 3.0, 2)],
                "per_linia_znane": [round(z_sc, 2)],
                "per_linia_nowe": [round(n_sc, 2)],
                "sr_tok_znane": round(float(np.mean(token_lens[(arm, "test-znane")])), 1),
                "sr_tok_nowe": round(float(np.mean(token_lens[(arm, "test-nowe")])), 1),
                "werdykty_znane": dict(verdict_counts[(arm, "test-znane")]),
                "werdykty_nowe": dict(verdict_counts[(arm, "test-nowe")]),
            }
        else:
            z_lines, n_lines, c_lines = [], [], []
            for L in LINIE:
                zs, zc = scores_by_template(arm, L, szab_znane, znane_keys)
                ns, nc = scores_by_template(arm, L, szab_nowe, nowe_keys)
                z_sc = float(zs.sum() / zc.sum())
                n_sc = float(ns.sum() / nc.sum())
                z_lines.append(z_sc)
                n_lines.append(n_sc)
                c_lines.append((2 * z_sc + n_sc) / 3.0)
            summary[arm] = {
                "znane": round(float(np.mean(z_lines)), 2),
                "nowe": round(float(np.mean(n_lines)), 2),
                "caly": round(float(np.mean(c_lines)), 2),
                "per_linia_caly": [round(x, 2) for x in c_lines],
                "per_linia_znane": [round(x, 2) for x in z_lines],
                "per_linia_nowe": [round(x, 2) for x in n_lines],
                "sr_tok_znane": round(float(np.mean(token_lens[(arm, "test-znane")])), 1),
                "sr_tok_nowe": round(float(np.mean(token_lens[(arm, "test-nowe")])), 1),
                "werdykty_znane": dict(verdict_counts[(arm, "test-znane")]),
                "werdykty_nowe": dict(verdict_counts[(arm, "test-nowe")]),
            }

    # Sparowane porównania z bootstrapem 10 000 po całych szablonach (ważone liczbą zadań w szablonie)
    rng = np.random.default_rng(BOOT_SEED)
    idx_z = rng.integers(0, len(znane_keys), size=(BOOT_N, len(znane_keys)))
    idx_n = rng.integers(0, len(nowe_keys), size=(BOOT_N, len(nowe_keys)))

    pary = [
        ("U0", "W_all"),
        ("U0", "W_m0"),
        ("U0", "W_m0_tok"),
        ("W_m0", "W_all"),
        ("W_m0_tok", "W_all"),
        ("U0_dpo", "U0"),
        ("U0_dpo", "U0_sft2"),
        ("U0_dpo_nll", "U0"),
        ("U0_dpo_nll", "U0_sft2"),
        ("U0_sft2", "U0"),
        ("U0", "M0"),
        ("W_all", "M0"),
        ("W_m0", "M0"),
    ]
    comparisons = {}
    zc_vec = np.array([len(szab_znane[sz]) for sz in znane_keys], dtype=np.float64)
    nc_vec = np.array([len(szab_nowe[sz]) for sz in nowe_keys], dtype=np.float64)
    for a, b in pary:
        dz_mat = np.stack([scores_by_template(a, L, szab_znane, znane_keys)[0] - scores_by_template(b, L, szab_znane, znane_keys)[0] for L in LINIE])
        dn_mat = np.stack([scores_by_template(a, L, szab_nowe, nowe_keys)[0] - scores_by_template(b, L, szab_nowe, nowe_keys)[0] for L in LINIE])

        dz_lines = dz_mat.sum(axis=1) / zc_vec.sum()
        dn_lines = dn_mat.sum(axis=1) / nc_vec.sum()
        dc_lines = (2 * dz_lines + dn_lines) / 3.0

        # Bootstrap po szablonach (średnia po 3 liniach na szablon, dzielona przez łączną liczbę zadań w wylosowanych szablonach)
        dz_tpl = dz_mat.mean(axis=0)
        dn_tpl = dn_mat.mean(axis=0)
        boot_z = dz_tpl[idx_z].sum(axis=1) / zc_vec[idx_z].sum(axis=1)
        boot_n = dn_tpl[idx_n].sum(axis=1) / nc_vec[idx_n].sum(axis=1)
        boot_c = (2 * boot_z + boot_n) / 3.0

        def pack(lines_v, boot_v):
            lo, hi = float(np.percentile(boot_v, 2.5)), float(np.percentile(boot_v, 97.5))
            return {
                "mean": round(float(np.mean(lines_v)), 2),
                "sd": round(float(np.std(lines_v, ddof=1)), 2),
                "lines": [round(float(x), 2) for x in lines_v],
                "ci95": [round(lo, 2), round(hi, 2)],
                "verdict": rozstrzygnij(lines_v, lo, hi),
            }

        comparisons[f"{a} - {b}"] = {
            "caly": pack(dc_lines, boot_c),
            "znane": pack(dz_lines, boot_z),
            "nowe": pack(dn_lines, boot_n),
        }

    return {"summary": summary, "comparisons": comparisons}


def analyze_he(rows, col_ok: str, col_verd: str):
    per_task = collections.defaultdict(list)
    verdicts = collections.defaultdict(collections.Counter)
    tokens = collections.defaultdict(list)
    task_ids = sorted({r["id"] for r in rows})
    assert len(task_ids) == 158

    for r in rows:
        w = r["wariant"]
        L = int(r["linia"])
        per_task[(w, L, r["id"])].append(int(r[col_ok]))
        verdicts[w][r[col_verd]] += 1
        tokens[w].append(int(r["tokeny"]))

    def vec(arm, L):
        key_L = 0 if arm == "M0" else L
        return np.array([100.0 * float(np.mean(per_task[(arm, key_L, z)])) for z in task_ids], dtype=np.float64)

    summary = {}
    for arm in WARIANTY:
        if arm == "M0":
            v = float(vec("M0", 0).mean())
            summary[arm] = {"score": round(v, 2), "lines": [round(v, 2)], "sr_tok": round(float(np.mean(tokens[arm])), 1), "werdykty": dict(verdicts[arm])}
        else:
            ls = [float(vec(arm, L).mean()) for L in LINIE]
            summary[arm] = {"score": round(float(np.mean(ls)), 2), "lines": [round(x, 2) for x in ls], "sr_tok": round(float(np.mean(tokens[arm])), 1), "werdykty": dict(verdicts[arm])}

    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(task_ids), size=(BOOT_N, len(task_ids)))
    pary = [
        ("U0", "W_all"), ("U0", "W_m0"), ("U0", "W_m0_tok"), ("W_m0", "W_all"),
        ("U0_dpo", "U0"), ("U0_dpo", "U0_sft2"),
        ("U0_dpo_nll", "U0"), ("U0_dpo_nll", "U0_sft2"),
        ("U0_sft2", "U0"), ("U0", "M0"), ("W_all", "M0"), ("W_m0", "M0"),
    ]
    comparisons = {}
    for a, b in pary:
        mat = np.stack([vec(a, L) - vec(b, L) for L in LINIE])
        lines_v = mat.mean(axis=1)
        boot_v = mat.mean(axis=0)[idx].mean(axis=1)
        lo, hi = float(np.percentile(boot_v, 2.5)), float(np.percentile(boot_v, 97.5))
        comparisons[f"{a} - {b}"] = {
            "mean": round(float(np.mean(lines_v)), 2),
            "sd": round(float(np.std(lines_v, ddof=1)), 2),
            "lines": [round(float(x), 2) for x in lines_v],
            "ci95": [round(lo, 2), round(hi, 2)],
            "verdict": rozstrzygnij(lines_v, lo, hi),
        }
    return {"summary": summary, "comparisons": comparisons}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wyniki-dir", type=pathlib.Path, required=True)
    ap.add_argument("--out-json", type=pathlib.Path, required=True)
    args = ap.parse_args()

    wew = analyze_internal(load_csv(args.wyniki_dir / "werdykty_wew.csv"))
    he_rows = load_csv(args.wyniki_dir / "werdykty_he.csv")
    he_rp08 = analyze_he(he_rows, "zaliczone_rp08", "werdykt_rp08")
    he_orig = analyze_he(he_rows, "zaliczone_orig", "werdykt_orig")

    out = {"wewnetrzny": wew, "humaneval_rp08": he_rp08, "humaneval_orig": he_orig}
    args.out_json.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    print("=== WYNIKI GM01: TEST WEWNĘTRZNY (3 linie x 3 powtórzenia) ===")
    print(f"{'Wariant':12s} {'Znane':>7s} {'Nowe(OOD)':>10s} {'Cały':>7s} {'HE-RP08':>9s} {'HE-orig':>9s}")
    for arm in WARIANTY:
        s = wew["summary"][arm]
        hr = he_rp08["summary"][arm]["score"]
        ho = he_orig["summary"][arm]["score"]
        print(f"{arm:12s} {s['znane']:6.2f}% {s['nowe']:9.2f}% {s['caly']:6.2f}% {hr:8.2f}% {ho:8.2f}%")

    print("\n=== KLUCZOWE RÓŻNICE (OOD + HumanEval RP08) ===")
    for k in ("U0 - W_all", "U0 - W_m0", "U0 - W_m0_tok", "W_m0 - W_all", "U0_dpo - U0", "U0_dpo - U0_sft2", "U0_dpo_nll - U0", "U0_dpo_nll - U0_sft2"):
        n = wew["comparisons"][k]["nowe"]
        c = wew["comparisons"][k]["caly"]
        h = he_rp08["comparisons"][k]
        print(f"{k:18s} | Cały: {c['mean']:+6.2f} {c['ci95']} [{c['verdict']}]")
        print(f"{'':18s} | OOD:  {n['mean']:+6.2f} {n['ci95']} {n['lines']} [{n['verdict']}]")
        print(f"{'':18s} | HE08: {h['mean']:+6.2f} {h['ci95']} {h['lines']} [{h['verdict']}]")


if __name__ == "__main__":
    main()
