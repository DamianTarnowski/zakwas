#!/usr/bin/env python3
"""GM01: Pobranie i podział przypiętego HumanEval-CS (MultiPL-E @ 28441b6024...)."""
import argparse
import hashlib
import json
import pathlib
import re
import urllib.request

REV = "28441b6024e71d4a1c1c0f6bf171c935cd5a43f2"
DIGEST = "cfbfb0bf7d899a3f01f7a130274abf85c46cad678305a98143310abaf2759c54"
URL = f"https://huggingface.co/datasets/nuprl/MultiPL-E/resolve/{REV}/humaneval-cs/test-00000-of-00001.parquet"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=pathlib.Path, required=True)
    args = ap.parse_args()

    import pyarrow.parquet as pq

    args.out_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = args.out_dir / "humaneval-cs.parquet"
    if not parquet_path.exists():
        print("Pobieram", URL, flush=True)
        with urllib.request.urlopen(URL, timeout=60) as resp:
            parquet_path.write_bytes(resp.read())

    got = sha256_bytes(parquet_path.read_bytes())
    assert got == DIGEST, f"Niezgodny SHA-256 parquet: {got} != {DIGEST}"

    rows = pq.read_table(parquet_path, use_threads=False).to_pylist()
    assert len(rows) == len({r["name"] for r in rows}) == 158

    questions, checks = [], []
    for row in rows:
        assert row["language"] == "cs"
        imports, method = row["prompt"].split("class Problem {", 1)
        doc, signature = method.rstrip().rsplit("\n", 1)
        sig = signature.strip().removesuffix("{").strip()
        m = re.fullmatch(r"public static .+? (\w+)\(.*\)", sig)
        assert m and re.fullmatch(r"HumanEval_\d+_\w+", row["name"]), row["name"]
        desc = "\n".join(re.sub(r"^\s*// ?", "", line) for line in doc.strip().splitlines())
        tests = row["tests"]
        assert tests.strip().startswith("}") and tests.count("public static void Main(") == 1
        assertions = [line.strip() for line in tests.splitlines() if "Debug.Assert(" in line]
        assert assertions and all(a.startswith("Debug.Assert(") and a.endswith(");") for a in assertions)
        assert len(assertions) == tests.count("Debug.Assert(")
        questions.append({"id": row["name"], "name": m.group(1), "signature": sig, "text": desc})
        checks.append({"id": row["name"], "name": m.group(1), "signature": sig, "imports": imports, "assertions": assertions})

    for name, items in [("questions", questions), ("checks", checks)]:
        p = args.out_dir / f"{name}.json"
        p.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"{name}.json: {len(items)} pozycji, sha256={sha256_bytes(p.read_bytes())}")

    sumy = []
    for n in ("humaneval-cs.parquet", "questions.json", "checks.json"):
        p = args.out_dir / n
        sumy.append(f"{sha256_bytes(p.read_bytes())}  {n}")
    (args.out_dir / "sumy.txt").write_text("\n".join(sumy) + "\n", encoding="utf-8", newline="\n")
    print("Asercji razem:", sum(len(c["assertions"]) for c in checks))


if __name__ == "__main__":
    main()
