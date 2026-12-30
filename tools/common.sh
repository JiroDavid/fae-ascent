# shared by pair.sh, sheet.sh and beat.sh
TOOLS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${FAE_PY:-/mnt/e/tools/fae-py/bin/python3}"

film() {
    local p="$1"
    case "$p" in [A-Za-z]:\\*) p="$(wslpath "$p")" ;; esac
    [ -f "$p" ] || { echo "no such film: $1" >&2; exit 2; }
    printf '%s' "$p"
}

# a crop given as w:h:x:y goes in front of the scaling
fit() { echo "${1:+crop=$1,}scale=$2:$3:force_original_aspect_ratio=decrease:flags=lanczos"; }
