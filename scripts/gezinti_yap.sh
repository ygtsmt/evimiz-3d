#!/bin/bash
# Evi kur -> isiklari pisir -> gezintiyi guncelle.  ./scripts/gezinti_yap.sh [web_aktar secenekleri]
cd "$(dirname "$0")/.."; B=/Applications/Blender.app/Contents/MacOS/Blender
./.venv/bin/python scripts/walls.py && ODA_ISIK=1 $B -b --factory-startup -P scripts/build.py 2>&1 | grep -E 'KAYDED|Error|Traceback' 
python3 scripts/kilit.py $B -b ev.blend -P scripts/web_aktar.py -- "$@" 2>&1 | grep --line-buffered -E 'birim|PISTI|GLB|Error|Traceback|line ' | grep --line-buffered -v Extracting
./.venv/bin/python scripts/web_doku.py; ./.venv/bin/python scripts/web_isik.py
