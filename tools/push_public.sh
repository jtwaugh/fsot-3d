#!/bin/sh
# Push main to the public repository, leaving out the word list that has no licence.
# The same input gives the same commits, so later pushes are ordinary fast-forwards.
set -eu
url=https://github.com/jtwaugh/fsot-3d.git
left_out=lit/economy/finnish/finnish-44040.txt
root=$(cd "$(dirname "$0")/.." && pwd)
copy=$(mktemp -d)
trap 'rm -rf "$copy"' EXIT
git clone --quiet --no-local --single-branch --branch main "$root" "$copy/repo"
cd "$copy/repo"
FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch --index-filter \
    "git rm --quiet --cached --ignore-unmatch $left_out" main >/dev/null
if [ -n "$(git log --oneline main -- "$left_out")" ]; then
    echo "$left_out is still in the history; nothing pushed" >&2
    exit 1
fi
[ "${1:-}" = "--dry-run" ] && { git log --oneline -3 main; git ls-files | wc -l; exit 0; }
git push "$url" main:main
