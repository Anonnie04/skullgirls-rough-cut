#!/usr/bin/env bash
# Run combat and encrypted multiplayer tests against local Steam archives.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
build=${BUILD_DIR:-build-linux}
data=${1:-"$root/runtime/data02"}
if [[ $# -eq 0 && ! -f "$data/characters-foits.gfs" && -f "$root/runtime/data01/characters-foits.gfs" ]]; then
    data="$root/runtime/data01"
fi
[[ -f "$data/characters-foits.gfs" ]] || { echo 'Prepare the local game data first.' >&2; exit 1; }
cmake -S . -B "$build" -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DSKULLGIRLS_TEST_DATA_DIR="$data"
cmake --build "$build" --parallel "${BUILD_JOBS:-2}" --target \
    {filia,cerebella,peacock,parasoul,msfortune,painwheel,intro,reference,netplay}-moves-test
ctest --test-dir "$build" --output-on-failure -R '^((filia|cerebella|peacock|parasoul|msfortune|painwheel|intro|reference|netplay)-moves|netplay-online)$'
