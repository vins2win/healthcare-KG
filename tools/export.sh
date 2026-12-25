#!/bin/bash
# Regenerates the .drawio files from diagrams.py and exports editable PNGs (draw.io model embedded).
# Usage: ./export.sh            # all diagrams
#        ./export.sh 04 11      # only the listed numbers
cd "$(dirname "$0")"
DRAWIO="${DRAWIO_BIN:-/Applications/draw.io.app/Contents/MacOS/draw.io}"
python3 diagrams.py "$@" >/dev/null || exit 1
for f in ../diagrams/*.drawio; do
  b=$(basename "$f" .drawio)
  if [ $# -gt 0 ]; then case " $* " in *" ${b:0:2} "*) ;; *) continue;; esac; fi
  "$DRAWIO" -x -f png -e -s 2 -b 10 -o "../diagrams/$b.drawio.png" "$f" >/dev/null 2>&1
  echo "$b"
done
