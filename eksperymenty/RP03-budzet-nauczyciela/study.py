"""Two frozen student designs. Choose RP05 explicitly, leaving RP03 as the original default."""
import os
from pathlib import Path

STUDY=os.environ.get("ZAKWAS_STUDY","RP03")
if STUDY=="RP03":
    COMPARISONS=("B2","S2","B4","S4")
    REFERENCE="W"
    SEED_BASE=7000
elif STUDY=="RP05":
    COMPARISONS=("C0","C1","C2","CD","CB")
    REFERENCE="CW"
    SEED_BASE=8000
else:
    raise ValueError("unknown study")
TOP=Path(STUDY.lower())
