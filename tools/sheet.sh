#!/bin/bash
# sheet.sh VIDEO OUT.jpg START DURATION [TILES]
# One event, at most 12 tiles of 640x360, evenly over the window (every 30 fps frame when the window is that short).
# CROP=w:h:x:y (source pixels) cuts to the fighter or the hands. A Windows path (E:\...) works too.
set -euo pipefail
. "$(dirname "$0")/common.sh"
[ $# -ge 4 ] || { sed -n 2,4p "$0"; exit 2; }
src=$(film "$1"); out="$2"; start="$3"; len="$4"; want="${5:-12}"
[ "$want" -le 12 ] || { echo "at most 12 tiles, make a second sheet for a second event" >&2; exit 2; }
n=$(awk -v l="$len" -v w="$want" 'BEGIN { n = int(l * 30 + 0.5); if (n > w) n = w; if (n < 1) n = 1; print n }')
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cells=()
for ((i = 0; i < n; i++)); do
    t=$(awk -v s="$start" -v l="$len" -v n="$n" -v i="$i" 'BEGIN { printf "%.4f", s + l * i / n }')
    f="$tmp/$i.png"
    ffmpeg -v error -y -ss "$t" -i "$src" -frames:v 1 -vf "$(fit "${CROP:-}" 640 360)" "$f"
    [ -f "$f" ] && cells+=("$f|$(printf '%.2f s' "$t")")
done
[ ${#cells[@]} -gt 0 ] || { echo "no frames in that window" >&2; exit 1; }
cols=4
[ ${#cells[@]} -ge 4 ] || cols=${#cells[@]}
"$PY" -I "$TOOLS/tiles.py" "$out" $cols 640 360 "${cells[@]}"
