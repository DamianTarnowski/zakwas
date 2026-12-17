#!/usr/bin/env bash
# Execute only on an isolated, temporary Ubuntu 24.04 x86-64 Azure CPU VM.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
mkdir -p bin evidence weights hf
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
date -u
lscpu > evidence/hardware.txt
sha256sum -c adapters.sha256 > evidence/adapters.checked
echo 'a9378321a13e50b41ef0807a5d503e3bad69dc581b73374a14cd82850bbea53b  questions.json
cb293320321af1b58064b4aca71642a2129990d19b31b0bcfe0b2e8bf03f1f99  checks.json' | sha256sum -c -
sudo env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=2 update -qq
sudo env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=2 install -qq -y --no-install-recommends \
  python3-venv bubblewrap libgomp1 libicu74 libnuma1 ca-certificates curl
python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -q 'numpy==2.2.6' 'gguf==0.19.0' 'tokenizers==0.22.1'
.venv/bin/python -m pip freeze > evidence/pip.txt
if [ ! -x bin/llama-server ]; then
  curl -fsSL --retry 3 --max-time 120 'https://github.com/ggml-org/llama.cpp/releases/download/b13385/llama-b13385-bin-ubuntu-x64.tar.gz' -o llama.tar.gz
  echo 'a2c21b2991bfeb288d178a7d8ec14ccdf015a8efed5705d1284b659fa1b4f687  llama.tar.gz' | sha256sum -c -
  tar -xzf llama.tar.gz --strip-components=1 -C bin
fi
LD_LIBRARY_PATH="$PWD/bin" ./bin/llama-server --version > evidence/llama-version.txt 2>&1
.venv/bin/python convert.py 1.5B | tee evidence/base.sha256
.venv/bin/python convert.py adapters | tee evidence/converted.sha256
.venv/bin/python generate.py probe M0 U1-z4
if [ ! -x /opt/dotnet/dotnet ]; then
  curl -fsSL --retry 3 --max-time 240 'https://builds.dotnet.microsoft.com/dotnet/Sdk/11.0.101/dotnet-sdk-11.0.101-linux-x64.tar.gz' -o dotnet.tar.gz
  echo '295c0ef8402bc44557afca3ec502aae5cff0fd3b0311e3aa617b15b04d5346bec039012c109fc27f116ab4db2b96f3af0846d72b38dfc5fd7d1aa2c0fc2d6c06  dotnet.tar.gz' | sha512sum -c -
  sudo install -d -m 755 /opt/dotnet
  sudo sh -c 'umask 022; tar --no-same-owner -xzf dotnet.tar.gz -C /opt/dotnet'
fi
/opt/dotnet/dotnet --list-sdks > evidence/dotnet.txt
.venv/bin/python judge.py preflight | tee evidence/preflight.log
date -u
