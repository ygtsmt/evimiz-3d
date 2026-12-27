#!/bin/bash
# Cift tikla: evin gezintisini tarayicida acar. Kapatmak icin bu pencereyi kapat.
K="$0"; [ -L "$K" ] && K="$(readlink "$K")"
cd "$(dirname "$K")/gezinti" 2>/dev/null || cd "$HOME/projects/ev-3d/gezinti" || exit 1
P=8130   # adres hep ayni kalsin: kaydettigin secenekler bu adrese bagli
clear; echo
if curl -s -m 2 "http://localhost:$P/data/ev.json" | grep -q yuru; then echo "  Zaten açık, tarayıcıda gösteriyorum."; open "http://localhost:$P"; exit 0; fi
while lsof -iTCP:$P -sTCP:LISTEN -t >/dev/null 2>&1; do P=$((P+1)); done
echo "  Evin tarayıcıda açılıyor: http://localhost:$P"; echo "  Gezerken bu pencereyi açık bırak, bitince kapat."; echo
(sleep 1; open "http://localhost:$P") &
exec python3 ../scripts/sunucu.py . $P
