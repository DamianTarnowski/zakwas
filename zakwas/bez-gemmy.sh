#!/bin/sh
# Uruchamia polecenie na Macu mini ze zdjętą gemma4:26b i przywraca ją po zakończeniu,
# także wtedy, gdy polecenie się wywróci albo zostanie przerwane.
#
#   nohup ./bez-gemmy.sh <polecenie...> > log 2>&1 &
#
# Agent com.ollama.warm-26b co 5 minut wczytuje gemmę, więc na czas pracy go wyładowujemy.
# Przywrócenie = ponowne załadowanie agenta (ma RunAtLoad, więc od razu wczyta gemmę).

AGENT=com.ollama.warm-26b
PLIST="$HOME/Library/LaunchAgents/$AGENT.plist"
DOMENA="gui/$(id -u)"
OLLAMA=http://127.0.0.1:11434
BLOKADA="$HOME/zakwas/bez-gemmy.lock"

mkdir -p "$HOME/zakwas"
if ! mkdir "$BLOKADA" 2>/dev/null; then
  echo "[bez-gemmy] inny przebieg Zakwasu już trwa ($BLOKADA)"; exit 3
fi

przywroc() {
  trap - EXIT INT TERM HUP
  echo "[bez-gemmy] $(date '+%F %T') przywracam gemmę"
  launchctl bootstrap "$DOMENA" "$PLIST" 2>/dev/null || launchctl kickstart "$DOMENA/$AGENT" 2>/dev/null
  if ! launchctl print "$DOMENA/$AGENT" >/dev/null 2>&1; then
    echo "[bez-gemmy] UWAGA: agent $AGENT nie wrócił, wczytuję gemmę ręcznie"
    /bin/sh "$HOME/ollama/warm-26b.sh"
  fi
  rmdir "$BLOKADA" 2>/dev/null
}
trap przywroc EXIT
trap 'exit 130' INT TERM HUP

echo "[bez-gemmy] $(date '+%F %T') w pamięci Ollamy: $(curl -s --max-time 10 $OLLAMA/api/ps)"
launchctl bootout "$DOMENA/$AGENT" 2>/dev/null
curl -s -o /dev/null --max-time 60 -X POST $OLLAMA/api/generate \
  -H 'Content-Type: application/json' -d '{"model":"gemma4:26b","keep_alive":0}'
i=0
while curl -s --max-time 10 $OLLAMA/api/ps | grep -q '"name":'; do
  i=$((i + 1))
  if [ $i -gt 30 ]; then echo "[bez-gemmy] Ollama nadal trzyma model, rezygnuję"; exit 4; fi
  sleep 2
done
echo "[bez-gemmy] $(date '+%F %T') pamięć wolna, start: $*"

"$@"
kod=$?
echo "[bez-gemmy] $(date '+%F %T') polecenie zakończone kodem $kod"
exit $kod
