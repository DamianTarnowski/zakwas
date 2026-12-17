"""Independent check via SQL ranking and the hypergeometric probability of a clean first hit."""
import argparse
import json
from math import comb,isclose
from pathlib import Path
import sqlite3

def verify(root):
    summary=json.loads((root/"summary.json").read_text(encoding="utf-8"))
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE a(q TEXT, n INTEGER, ok INTEGER, good INTEGER, toks INTEGER, PRIMARY KEY(q,n))")
    tested=0
    for z in range(1,7):
        exp = "E05" if z>3 else "E04"
        report=summary[exp]["seeds"][str(z)]
        for teacher in ["G1","M0"]:
            db.execute("DELETE FROM a")
            def read(suffix):
                path=root/f"wyniki/{exp}/z{z}/pulaB-{teacher}.proby.{suffix}.jsonl"
                return [json.loads(v) for v in path.read_bytes().splitlines()]
            wide={(v["id"],v["proba"]):v["dobrze_szerzej"] for v in read("szerzej")}
            db.executemany("INSERT INTO a VALUES (?,?,?,?,?)",
                [(v["id"],v["proba"],v["dobrze"],wide.get((v["id"],v["proba"]),False),v["tokeny"])
                 for v in read("oceny")])
            distribution=list(db.execute("SELECT SUM(ok),SUM(good) FROM a GROUP BY q"))
            assert len(distribution)==450
            for k in range(1,5):
                row=report["arms"][f"{teacher}-{k}"]
                sql="""WITH sel AS (
                         SELECT *, ROW_NUMBER() OVER (PARTITION BY q ORDER BY n) r FROM a
                       ), hit AS (
                         SELECT q, MIN(r) first FROM sel WHERE ok=1 AND r<=? GROUP BY q
                       )
                       SELECT SUM(CASE WHEN r=first THEN good ELSE 0 END), COUNT(DISTINCT hit.q),
                              SUM(toks), SUM(r<=COALESCE(first,?)),
                              SUM(CASE WHEN r<=COALESCE(first,?) THEN toks ELSE 0 END)
                       FROM sel LEFT JOIN hit USING(q) WHERE r<=?"""
                vals=db.execute(sql,(k,k,k,k)).fetchone()
                assert vals==tuple(row[t] for t in ("correct","accepted","tokens","stop_attempts","stop_tokens"))
                exp_good = sum(g/o*(1-comb(4-o,k)/comb(4,k)) for o,g in distribution if o)
                assert isclose(exp_good,row["over_orders"],abs_tol=1e-7)
                tested+=1
    print("verified",tested,"rows by SQL and hypergeometric calculation")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=Path)
    verify(ap.parse_args().root)
