"""Verify the archive of new adapters without extracting or loading a model on the workstation."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile
from study import COMPARISONS, REFERENCE


def check(archive,root,expected,rep):
    with archive.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==expected
    arms=list(COMPARISONS)+([REFERENCE] if rep==1 else [])
    files={}
    for z in range(4,7):
        for arm in arms:
            tag=f"{arm}r{rep}"
            stat=json.loads((root/f"{tag}-z{z}.stat.json").read_bytes())
            assert stat["tag"]==f"{tag}-z{z}" and stat["repeat"]==rep
            files[f"adaptery/data-z{z}/{tag}/adapters.safetensors"]=stat["weights_sha256"]
            files[f"adaptery/data-z{z}/{tag}/adapter_config.json"]=None
    with tarfile.open(archive,mode="r|") as tf:
        for record in tf:
            assert record.name in files and record.isfile() and not record.issparse()
            required=files.pop(record.name)
            src=tf.extractfile(record)
            if required is None:
                assert record.size<512
                cfg=json.loads(src.read())
                assert cfg=={"fine_tune_type":"lora","num_layers":28,
                             "lora_parameters":{"rank":8,"dropout":0.0,"scale":20.0}}
                continue
            assert 36_900_000<record.size<37_100_000
            hasher=hashlib.sha256()
            header=src.read(8)
            size=int.from_bytes(header,"little")
            assert 0<size<100000
            meta=src.read(size)
            tensors=json.loads(meta)
            assert len(tensors)==392
            offset=0
            for desc in sorted(tensors.values(),key=lambda x:x["data_offsets"][0]):
                a,b=desc["data_offsets"]
                h,w=desc["shape"]
                assert a==offset and b-a==4*h*w and desc["dtype"]=="F32" and 8 in [h,w]
                offset=b
            assert offset+size+8==record.size
            hasher.update(header)
            hasher.update(meta)
            while chunk:=src.read(1024**2):hasher.update(chunk)
            assert hasher.hexdigest()==required
    assert not files
    print(len(arms)*3,"verified adapters, repetition",rep,expected)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("archive",type=Path)
    ap.add_argument("root",type=Path)
    ap.add_argument("expected")
    ap.add_argument("rep",type=int)
    args=ap.parse_args()
    check(args.archive,args.root,args.expected,args.rep)
