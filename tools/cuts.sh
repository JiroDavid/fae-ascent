#!/bin/bash
# cuts.sh [--force] : cuts art/refs/cuts/<name>.mp4 out of the reference films as art/refs/cuts/INDEX.tsv says.
# The films are only read. Cuts that are there already stay unless --force.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
missing=0
while IFS=$'\t' read -r name src start len _ crop _; do
    case "$name" in ""|\#*) continue ;; esac
    out="$root/art/refs/cuts/$name.mp4"
    case "$src" in /*) ;; *) src="$root/$src" ;; esac
    [ -f "$out" ] && [ "${1:-}" != "--force" ] && continue
    if [ ! -f "$src" ]; then echo "$name: film is gone: $src" >&2; missing=1; continue; fi
    filter="fps=30"
    [ "$crop" = "-" ] || filter="$filter,crop=$crop"
    ffmpeg -nostdin -v error -y -ss "$start" -t "$len" -i "$src" -an -vf "$filter" -c:v libx264 -crf 18 -pix_fmt yuv420p "$out"
    echo "$out"
done < "$root/art/refs/cuts/INDEX.tsv"
exit $missing
