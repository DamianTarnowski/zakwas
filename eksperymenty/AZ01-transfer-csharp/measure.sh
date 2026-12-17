#!/usr/bin/env bash
# Ubuntu 24.04 x86-64 Azure D8as_v6. Run from the isolated AZ01 working directory.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false DOTNET_CLI_TELEMETRY_OPTOUT=1
cores=0,2,4,6
py=.venv/bin/python
run_group() {
  local arm
  for arm in "$@"; do
    date -u
    taskset -c "$cores" "$py" generate.py exam "$arm"
    "$py" judge.py "$arm"
  done
}
case "$1" in
  time)
    taskset -c "$cores" "$py" generate.py timing M0
    taskset -c "$cores" "$py" generate.py nowe U1-z4 ;;
  core)
    run_group M0 U0-z4 U1-z4 U0-z5 U1-z5 U0-z6 U1-z6 UG-z1 UG-z2 UG-z3 ;;
  more)
    run_group D-z4 G1-z4 D-z5 G1-z5 D-z6 G1-z6 ;;
  compare)
    "$py" convert.py 3B | tee evidence/3B.sha256
    run_group 3B ;;
  *) echo "Use time, core, more or compare"; exit 2 ;;
esac
date -u
