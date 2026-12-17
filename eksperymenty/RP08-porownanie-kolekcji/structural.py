"""RP08 sensitivity analysis. Rewrite only outer collection equality in pinned test harnesses."""
from pathlib import Path
import json
import hashlib
import re

HELPER=Path(__file__).with_name("CollectionChecks.cs").read_text(encoding="utf-8")
AUDITED={"named":(45,246),"solve":(45,246),"mbpp":(95,290)}


def rewrite(old):
    prefix="Debug.Assert("
    assert old.startswith(prefix) and old.endswith("));") and old.count(".Equals(")==1
    actual,right=old[len(prefix):-2].split(".Equals(")
    assert actual.endswith(")") and right.endswith(")")
    ref=right[:-1]
    assert ref.startswith(("(new List<","(new Dictionary<","(Tuple.Create("))
    assert old==prefix+actual+".Equals("+ref+"));"
    return prefix+"global::Rp08Value.Same("+actual+", "+ref+"));"


def transform(questions,checks,mode):
    result={}
    count=0
    for q,c in zip(questions,checks,strict=True):
        assert q["id"]==c["id"]
        sig=q["signature"].split("static ",1)[1].rsplit(" "+q["name"]+"(",1)[0]
        if not any(t in sig for t in ("List<","Dictionary<","[]")):
            assert not any(re.search(r"\.Equals\(\(new (?:List|Dictionary)<",a) for a in c["assertions"])
            continue
        assert all(t.startswith("Debug.Assert("+q["name"]+"(") for t in c["assertions"])
        result[q["id"]]=c|dict(assertions=[rewrite(s) for s in c["assertions"]])
        count+=len(c["assertions"])
    assert (len(result),count)==AUDITED[mode]
    return result


def files(mode):
    if mode=="mbpp":
        qs=Path("rp06/mbpp-questions.json")
        ck=Path("rp06/mbpp-checks.json")
    else:
        qs=Path(mode)/"questions.json"
        ck=Path(mode)/"checks.json"
    qrows=json.loads(qs.read_bytes())
    crows=json.loads(ck.read_bytes())
    corrected=transform(qrows,crows,mode)
    return {q["id"]:q for q in qrows},corrected


def activate():
    import local_judge
    assert Path(".rp-owner").is_file()
    assert Path(local_judge.__file__).resolve()==Path("local_judge.py").resolve()
    assert hashlib.sha256(Path("score.py").read_bytes()).hexdigest()=="b529836f2d7f72bd7c3b56771754c3be676f68ed2413f67ec6c48ebe624b469f"
    assert hashlib.sha256(Path("local_judge.py").read_bytes()).hexdigest()=="119bc47fae17eab3eed478680db178faa4ff4bab11c25ea52b21f031e1938849"
    if getattr(local_judge.build_source,"_rp08",False):return
    original=local_judge.build_source
    def with_equality(task,*args,**kwargs):
        src=original(task,*args,**kwargs)
        if any("global::Rp08Value.Same(" in t for t in task["assertions"]):
            assert "class Rp08Value" not in src
            src+="\n"+HELPER
        return src
    with_equality._rp08=True
    local_judge.build_source=with_equality


def probes():
    import local_judge
    activate()
    activate()
    header="using System;\nusing System.Collections.Generic;\n"
    probes=[
        ("List<long>","new(){1,2}","new List<long>{1,2}","pass"),
        ("List<long>","new(){2,1}","new List<long>{1,2}","wrong"),
        ("List<long>","new(){1}","new List<long>{1,2}","wrong"),
        ("List<List<long>>","new(){new(){1,2},new()}","new List<List<long>>{new(){1,2},new()}","pass"),
        ("List<List<long>>","new(){new(){9,2},new()}","new List<List<long>>{new(){1,2},new()}","wrong"),
        ("Dictionary<string,long>",'new(){{"b",2},{"a",1}}','new Dictionary<string,long>{{"a",1},{"b",2}}',"pass"),
        ("Dictionary<string,long>",'new(){{"a",1},{"b",3}}','new Dictionary<string,long>{{"a",1},{"b",2}}',"wrong"),
        ("Tuple<long,List<long>>","Tuple.Create(1L,new List<long>{2})","Tuple.Create(1L,new List<long>{2})","pass"),
        ("List<object>","new(){1}","new List<object>{1L}","wrong"),
        ("List<long>","new()","new List<long>()","pass"),
        ("Tuple<long,List<long>>","Tuple.Create(1L,new List<long>{3})","Tuple.Create(1L,new List<long>{2})","wrong"),
        ("List<long>","null","new List<long>()","wrong"),
    ]
    for kind,body,expected,result in probes:
        method=f"public static {kind} Probe() => {body};"
        raw=f"Debug.Assert(Probe().Equals(({expected})));"
        task=dict(imports=header,assertions=[raw])
        before=local_judge.evaluate(task,method)[0]
        after=local_judge.evaluate(task|dict(assertions=[rewrite(raw)]),method)[0]
        assert before==("exception" if body=="null" else "wrong") and after==result,(kind,before,after,result)
        print(kind,before,after,flush=True)
    print("RP08 probes passed",len(probes),flush=True)
