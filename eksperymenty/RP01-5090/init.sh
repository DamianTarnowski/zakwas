#!/usr/bin/env bash
# Run only on the short-lived RP01 worker, no API credentials.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
mkdir -p bin evidence weights hf
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
date -u
sha256sum -c pilot.sha256
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv >evidence/device.csv
cat evidence/device.csv
grep -q 'RTX 5090' evidence/device.csv
if [ ! -x .venv/bin/python ]; then python -m venv .venv; fi
.venv/bin/python -m pip install -q --disable-pip-version-check 'numpy==2.2.6' 'gguf==0.19.0' 'tokenizers==0.22.1'
.venv/bin/python -m pip freeze > evidence/pip.txt
get_dist() {
    local name="$1" hash="$2"
    curl -fsSL --retry 2 --max-time 240 "https://github.com/ggml-org/llama.cpp/releases/download/b13385/$name" -o "$name"
    echo "$hash  $name" | sha256sum -c -
    tar -xzf "$name" --strip-components=1 -C bin
}
if [ ! -x bin/llama-server ]; then
 get_dist llama-b13385-bin-ubuntu-cuda-12.8-x64.tar.gz 5b74dc91ebd9f88aa8472076791de2eb8011a797ac00b8f1b54ff0c2fbceac61
fi
export LD_LIBRARY_PATH="$PWD/bin:${LD_LIBRARY_PATH:-}"
if ! bin/llama-server --list-devices 2>&1 | grep -q 'RTX 5090'; then
 get_dist cudart-llama-b13385-bin-ubuntu-cuda-12.8-x64.tar.gz 1a70a7b7c0284c5d478b021ec9dfb8d724955d0e5d1ec1a3236c95bdc247ab2f
fi
bin/llama-server --list-devices >evidence/backends.txt 2>&1
grep 'RTX 5090' evidence/backends.txt
bin/llama-server --version >evidence/llama-version.txt 2>&1
.venv/bin/python convert.py 1.5B | tee evidence/base.sha256
.venv/bin/python gpu.py adapters | tee evidence/pilot-adapter.sha256
sha256sum -c parity.sha256
.venv/bin/python gpu.py probe M0 U1-z4
.venv/bin/python gpu.py clock M0 U1-z4
date -u
