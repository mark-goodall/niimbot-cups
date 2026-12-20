#!/bin/sh
# Compare the backend's bitmap packets with niimbluelib's for random test images.
#   git clone https://github.com/MultiMote/niimbluelib && (cd niimbluelib && npm install && npm run build)
#   NIIMBLUELIB=/path/to/niimbluelib tests/compare_niimbluelib/run.sh
# Images narrower than 96 dots differ on purpose: the backend centres them on the head.
set -e
: "${NIIMBLUELIB:?set NIIMBLUELIB to a built niimbluelib checkout}"
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fail=0
for spec in "320 96 1" "240 96 2" "600 96 3" "872 96 4"; do
    set -- $spec
    python3 "$here/encode.py" make "$tmp/t.pbm" "$1" "$2" "$3"
    python3 "$here/encode.py" enc "$tmp/t.pbm" > "$tmp/py.txt"
    NIIMBLUELIB=$NIIMBLUELIB node "$here/encode.js" "$tmp/t.pbm" > "$tmp/js.txt"
    if cmp -s "$tmp/py.txt" "$tmp/js.txt"; then r=IDENTICAL; else r=DIFFER; fail=1; fi
    echo "$1x$2 seed $3: $(wc -l < "$tmp/py.txt") packets, $r"
done
exit $fail
