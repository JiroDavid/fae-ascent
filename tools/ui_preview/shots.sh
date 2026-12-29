#!/bin/bash
# tools/ui_preview/shots.sh "fight bag" "phone desktop" -> art/out/ui/<scene>_<device>.png
cd "$(dirname "$0")/../.."
mkdir -p art/out/ui
tmp=$(mktemp -d)
for scene in $1; do
	for device in $2; do
		echo "== $scene $device"
		lune run tools/ui_preview/stage.luau "$scene" "$device" "$tmp/t.json"
		python3 tools/ui_preview/render.py "$tmp/t.json" "art/out/ui/${scene}_$device.png" ${BACK:-}
	done
done
rm -r "$tmp"
