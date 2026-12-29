#!/bin/bash
# tools/mapsheet.sh [ids] -> art/out/maps/<id>.png and <id>_ground.png, painted from the data of the game.
# Needs python with numpy, scipy and pillow; PYTHON=/path/to/python picks another one
cd "$(dirname "$0")/.."
mkdir -p art/out/maps
tmp=$(mktemp -d)
for id in ${1:-aster elderwood forge moonmere}; do
	lune run tools/mapsheet.luau "$id" "$tmp/land.json" && "${PYTHON:-python3}" tools/mapsheet.py "$tmp/land.json" art/out/maps
done
rm -r "$tmp"
