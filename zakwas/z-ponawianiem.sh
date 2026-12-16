#!/bin/sh
# Uruchamia etap na Macu mini przez bez-gemmy.sh i ponawia go, gdy się wywróci.
#
#   nohup kod/z-ponawianiem.sh <ile prób> <polecenie...> > log 2>&1 &
#
# Po co: bez-gemmy.sh zdejmuje gemmę i wyłącza agenta, który ją co 5 minut wczytuje, ale nie broni przed
# innym narzędziem, które w trakcie treningu wyśle żądanie do Ollamy. Ollama wczytuje wtedy gemmę
# (16 GB) i trening kończy się błędem „[METAL] ... Insufficient Memory” (16.12.2026, E03, ziarna 2 i 3).
# Tamto narzędzie ma pierwszeństwo: przed każdą próbą czekamy, aż od ostatniego żądania spoza Maca
# miną co najmniej 3 minuty, żeby nie zdejmować gemmy komuś, kto jej właśnie używa. Etapy pomijają pracę
# już zrobioną, więc ponowienie zaczyna od przerwanego kroku; przerwany trening rusza od początku
# (to samo ziarno, ten sam wynik).

PROB=$1; shift
LOG="$HOME/ollama/logs/ollama.log"
CISZA_S=180

od_ostatniego_zadania() { # sekundy od ostatniego żądania POST spoza Maca w logu Ollamy
  tail -c 300000 "$LOG" 2>/dev/null | "$HOME/zakwas/venv/bin/python" -c '
import datetime, re, sys, time
ost = None
for m in re.finditer(r"\[GIN\] (\d{4}/\d\d/\d\d) - (\d\d:\d\d:\d\d) \|[^|]*\|[^|]*\|\s*(\S+) \|\s*POST", sys.stdin.buffer.read().decode("utf-8", "replace")):
    if m.group(3) not in ("127.0.0.1", "::1"):
        ost = m
if ost is None:
    print(999999)
else:
    t = datetime.datetime.strptime(ost.group(1) + " " + ost.group(2), "%Y/%m/%d %H:%M:%S")
    print(int(time.time() - t.timestamp()))
'
}

n=1
while :; do
  while :; do
    s=$(od_ostatniego_zadania)
    [ "${s:-0}" -ge "$CISZA_S" ] && break
    echo "[z-ponawianiem] $(date '+%F %T') ktoś używał Ollamy $s s temu, czekam"
    sleep 60
  done
  echo "[z-ponawianiem] $(date '+%F %T') próba $n z $PROB: $*"
  "$HOME/zakwas/kod/bez-gemmy.sh" "$@"
  kod=$?
  if [ $kod -eq 0 ]; then exit 0; fi
  echo "[z-ponawianiem] $(date '+%F %T') próba $n zakończona kodem $kod"
  if [ $n -ge "$PROB" ]; then echo "[z-ponawianiem] wyczerpane próby"; exit $kod; fi
  n=$((n + 1))
  sleep 30
done
