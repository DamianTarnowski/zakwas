#!/usr/bin/env bash
# Dedicated, temporary E07 card only. No account or model-hub credentials.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
test "$(cat .rp-owner)" = codex-e07-20261217-bc92
sha256sum --quiet -c gpu.sha256
mkdir -p bin evidence weights hf incoming outgoing scratch
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
export PIP_DISABLE_PIP_VERSION_CHECK=1
date -u
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv >evidence/device.csv
cat evidence/device.csv
grep -q 'RTX 5090' evidence/device.csv
test "$(wc -l < evidence/device.csv)" -eq 2
df -h .
download_gate() {
    local uri="https://huggingface.co/Qwen/Qwen2.5-Coder-14B-Instruct-GGUF/resolve/d0a692ef765eefbf2fabb130b3cb2e8917e3d225/qwen2.5-coder-14b-instruct-q4_k_m.gguf"
    local expected=c1e659736d89ac1065fb495330fb824d94001974a4bfa78e7270e43476a8d940
    if ! test -s weights/14B.gguf; then
        curl -fsSL --retry 3 --connect-timeout 20 --max-time 600 --continue-at - "$uri" -o weights/14B.part
        echo "$expected  weights/14B.part" | sha256sum -c -
        mv weights/14B.part weights/14B.gguf
    fi
    echo "$expected  weights/14B.gguf" | sha256sum -c - > evidence/gate-check.txt
}
download_gate & download=$!
trap 'kill "$download" 2>/dev/null || true' EXIT
if [ ! -x .venv/bin/python ]; then python -m venv .venv; fi
.venv/bin/python -m pip install -q 'numpy==2.2.6' 'gguf==0.19.0' 'tokenizers==0.22.1'
.venv/bin/python -m pip freeze > evidence/pip.txt
get_dist() {
    local name="$1" hash="$2"
    curl -fsSL --retry 3 --max-time 300 "https://github.com/ggml-org/llama.cpp/releases/download/b13385/$name" -o "$name"
    echo "$hash  $name" | sha256sum -c -
    tar -xzf "$name" --strip-components=1 -C bin
}
if [ ! -x bin/llama-server ]; then
    get_dist llama-b13385-bin-ubuntu-cuda-12.8-x64.tar.gz 5b74dc91ebd9f88aa8472076791de2eb8011a797ac00b8f1b54ff0c2fbceac61
fi
export LD_LIBRARY_PATH="$PWD/bin:${LD_LIBRARY_PATH:-}"
bin/llama-server --list-devices >evidence/backends.txt 2>&1 || true
if ! grep -q 'RTX 5090' evidence/backends.txt; then
    get_dist cudart-llama-b13385-bin-ubuntu-cuda-12.8-x64.tar.gz 1a70a7b7c0284c5d478b021ec9dfb8d724955d0e5d1ec1a3236c95bdc247ab2f
fi
bin/llama-server --list-devices >evidence/backends.txt 2>&1
grep 'RTX 5090' evidence/backends.txt
bin/llama-server --version >evidence/llama-version.txt 2>&1
.venv/bin/python convert.py 1.5B | tee evidence/base.sha256
echo '17b2978e53a9f11abe3a53d3a30fc9ff56cfb8e8cb2f37589c0afaf352cc6c7c  weights/1.5B.gguf' | sha256sum -c -
sha256sum --quiet -c tokenizer.sha256
bash environment.sh
wait "$download"
trap - EXIT
date -u
