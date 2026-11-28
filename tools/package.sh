#!/bin/sh
# Builds "Project 12.zip" for submission. Run from anywhere:  sh tools/package.sh
# Refuses to run if an OS class fails the supplied checks.
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

for f in Array Keyboard Math Memory Output Screen String Sys; do
    if [ ! -f "$f.jack" ]; then
        echo "missing: $f.jack"
        exit 1
    fi
done

echo "Running the checks first."
uv run tools/runtests.py run

# The zip carries the eight OS classes. The compiler files, tests/ and out/ are left out.
tmp=$(mktemp -d)
rm -f "Project 12.zip"
zip -X "$tmp/Project 12.zip" Array.jack Keyboard.jack Math.jack Memory.jack Output.jack Screen.jack String.jack Sys.jack -x '*.DS_Store' > /dev/null
mv "$tmp/Project 12.zip" "Project 12.zip"
rmdir "$tmp"

echo "Created Project 12.zip:"
unzip -l "Project 12.zip"
