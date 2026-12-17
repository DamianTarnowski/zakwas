"""Jednorazowy podział przypiętego MBPP-CS. Nie wymaga modelu."""
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.request
import pyarrow.parquet as pq

REV = "28441b6024e71d4a1c1c0f6bf171c935cd5a43f2"
DIGEST = "92de984507738af72bcfb7be97382f1f5679e6417d6b719ad0aed381b677641f"
URL = f"https://huggingface.co/datasets/nuprl/MultiPL-E/resolve/{REV}/mbpp-cs/test-00000-of-00001.parquet"


def split(root):
    root.mkdir(exist_ok=True, parents=True)
    source = root / "mbpp-cs.parquet"
    if not source.exists():
        with urllib.request.urlopen(URL, timeout=60) as response:
            source.write_bytes(response.read())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == DIGEST
    data = pq.read_table(source, use_threads=False).to_pylist()
    assert len(data) == len({row["name"] for row in data}) == 386
    questions, checks = [], []
    for row in data:
        assert row["language"] == "cs"
        imports, method = row["prompt"].split("class Problem {", 1)
        doc, signature = method.rstrip().rsplit("\n", 1)
        sig = signature.strip().removesuffix("{").strip()
        match = re.fullmatch(r"public static .+? (\w+)\(.*\)", sig)
        assert match and re.fullmatch(r"mbpp_\d+_\w+", row["name"]), row["name"]
        desc = "\n".join(re.sub(r"^\s*// ?", "", line) for line in doc.strip().splitlines())
        tests = row["tests"]
        assert tests.strip().startswith("}") and tests.count("public static void Main(") == 1
        assertions = [line.strip() for line in tests.splitlines() if "Debug.Assert(" in line]
        assert assertions and all(t.startswith("Debug.Assert(") and t.endswith(");") for t in assertions)
        assert len(assertions) == tests.count("Debug.Assert(")
        questions.append(dict(id=row["name"], name=match[1], signature=sig, text=desc))
        checks.append(dict(id=row["name"], imports=imports, assertions=assertions))
    for name, items in [("questions", questions), ("checks", checks)]:
        path = root / f"{name}.json"
        path.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        print(name, len(items), hashlib.sha256(path.read_bytes()).hexdigest())
    count=sum(len(t["assertions"]) for t in checks)
    assert count==1199,count
    print("assertions",count)


if __name__ == "__main__":
    split(Path(sys.argv[1]))
