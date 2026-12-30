#!/bin/bash
# beat.sh VIDEO START LENGTH
# Motion per frame at 30 fps: how much the picture changed since the frame before. Low runs are holds, the spike is the
# strike. Only means something while the camera stands still. CROP=w:h:x:y leaves out HUD or a second person.
set -euo pipefail
. "$(dirname "$0")/common.sh"
[ $# -eq 3 ] || { sed -n 2,4p "$0"; exit 2; }
src=$(film "$1")
ffmpeg -v error -ss "$2" -t "$3" -i "$src" -an \
    -vf "fps=30,${CROP:+crop=$CROP,}format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" \
    -f null - | awk -F= -v start="$2" '
    /YAVG/ { v[++n] = $2; if ($2 > max) max = $2 }
    END {
        if (!n) { print "no frames" > "/dev/stderr"; exit 1 }
        printf "%5s %8s %7s\n", "frame", "seconds", "motion"
        for (i = 1; i <= n; i++) {
            bar = ""
            for (j = 0; j < (max > 0 ? v[i] / max * 40 : 0); j++) bar = bar "#"
            note = v[i] <= max * 0.12 ? "hold" : v[i] == max ? "PEAK" : ""
            printf "%5d %8.3f %7.2f %-40s %s\n", i, start + i / 30, v[i], bar, note
        }
    }'
