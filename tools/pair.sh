#!/bin/bash
# pair.sh REF.mp4 REF_CONTACT OURS.mp4 OURS_CONTACT OUT.jpg
# Reference above, ours below, the same frames (counted at 30 fps) before and after contact. Times are in seconds.
# BLIND=1 names the rows A and B in random order and puts which is which in OUT.key: hand the critic the jpg only.
# OFF="-4 0 4 8" picks the frames (at most 6). CROP_REF and CROP_OURS (w:h:x:y in source pixels) cut to the fighter or the hands.
set -euo pipefail
. "$(dirname "$0")/common.sh"
[ $# -eq 5 ] || { sed -n 2,5p "$0"; exit 2; }
read -ra off <<< "${OFF:--4 0 4 8}"
n=${#off[@]}
[ "$n" -le 6 ] || { echo "at most 6 frames a film, 12 tiles a sheet" >&2; exit 2; }
w=640; h=360
[ "$n" -le 4 ] || { w=480; h=270; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cells=()
row() {
    local src at crop="$3" who="$4" k t f
    src=$(film "$1"); at="$2"
    for k in "${off[@]}"; do
        t=$(awk -v a="$at" -v k="$k" 'BEGIN { printf "%.4f", a + k / 30 }')
        f="$tmp/${who}_$k.png"
        if awk -v t="$t" 'BEGIN { exit !(t >= 0) }'; then
            ffmpeg -v error -y -ss "$t" -i "$src" -frames:v 1 -vf "$(fit "$crop" $w $h)" "$f"
        fi
        [ -f "$f" ] || f=""
        cells+=("$f|$who $(printf '%+d' "$k")")
    done
}
first=REFERENCE; second=OURS; swap=0
if [ -n "${BLIND:-}" ]; then
    first=A; second=B; swap=$((RANDOM % 2))
fi
if [ "$swap" = 0 ]; then
    row "$1" "$2" "${CROP_REF:-}" $first
    row "$3" "$4" "${CROP_OURS:-}" $second
else
    row "$3" "$4" "${CROP_OURS:-}" $first
    row "$1" "$2" "${CROP_REF:-}" $second
fi
if [ -n "${BLIND:-}" ]; then
    [ "$swap" = 0 ] && echo "A = $1, B = $3" > "$5.key" || echo "A = $3, B = $1" > "$5.key"
fi
"$PY" -I "$TOOLS/tiles.py" "$5" "$n" $w $h "${cells[@]}"
