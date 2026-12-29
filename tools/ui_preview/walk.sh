#!/bin/bash
# tools/ui_preview/walk.sh "crowd dragged" "640x480 683x764": runs scenes without a picture and prints only what is wrong
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
bad=0
for scene in $1; do
	for size in $2; do
		said=$(lune run tools/ui_preview/stage.luau "$scene" "$size" "$tmp/t.json"; python3 tools/ui_preview/render.py "$tmp/t.json" -)
		if grep -q "PROBLEM\|OVERLAP\|OUTSIDE" <<<"$said"; then
			echo "$scene $size"
			grep "PROBLEM\|OVERLAP\|OUTSIDE" <<<"$said"
			bad=1
		fi
	done
done
rm -r "$tmp"
[ $bad = 0 ] && echo "nothing touches"
exit $bad
