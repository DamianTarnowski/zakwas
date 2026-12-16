#!/usr/bin/env bash
set -euo pipefail
umask 077
python -m venv --system-site-packages train-env
train-env/bin/python -m pip install --disable-pip-version-check -q 'numpy==2.2.6' 'transformers==4.57.1' 'gguf==0.19.0' 'safetensors==0.6.2' 'scipy==1.15.3' 'tokenizers==0.22.1'
mkdir -p rp03/evidence
train-env/bin/python -m pip list --format=freeze | grep -Ei '^(numpy|torch|triton|scipy|transformers|gguf|safetensors|tokenizers|huggingface[-_]hub)==' > rp03/evidence/env.txt
cat rp03/evidence/env.txt
train-env/bin/python - <<'PY'
from transformers import Qwen2Model, Qwen2Config
import torch
from scipy.optimize import milp
from safetensors.torch import save_file
print("PyTorch",torch.__version__,torch.cuda.get_device_name(0),torch.cuda.is_bf16_supported())
PY
