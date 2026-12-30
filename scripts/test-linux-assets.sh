#!/usr/bin/env bash
# Use --whole-game for the full asset-backed suite and extended mode checks.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
build=${BUILD_DIR:-build-linux}
whole=false
if [[ ${1:-} == --whole-game ]]; then
    whole=true
    shift
fi
if (( $# > 1 )); then
    echo "Usage: $0 [--whole-game] [data directory]" >&2
    exit 2
fi
data=${1:-"$root/runtime/data02"}
if [[ $# -eq 0 && ! -f "$data/characters-foits.gfs" && -f "$root/runtime/data01/characters-foits.gfs" ]]; then
    data="$root/runtime/data01"
fi
[[ -f "$data/characters-foits.gfs" ]] || { echo 'Prepare the local game data first.' >&2; exit 1; }
data=$(cd -- "$data" && pwd)
if $whole; then
    # CMake omits entire groups of tests if their inputs are absent.
    for archive in core characters-win music-win stages ui ui-win story_art ui-artgallery; do
        [[ -f "$data/$archive.gfs" ]] || { echo "Missing $data/$archive.gfs" >&2; exit 1; }
    done
fi
cmake -S . -B "$build" -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DSKULLGIRLS_TEST_DATA_DIR="$data"
if $whole; then
    cmake --build "$build" --parallel "${BUILD_JOBS:-2}"
    cd "$build"
    ctest --output-on-failure --parallel "${TEST_JOBS:-2}"
    ./story_roster-moves-test "$data" --all-fights
    ./story_roster-moves-test "$data" --dialogue
    ./lesson-moves-test "$data" --all-starts
    ./lesson-moves-test "$data" --objectives
    ./challenge-moves-test "$data" --keyboard
    exit 0
fi
cmake --build "$build" --parallel "${BUILD_JOBS:-2}" --target \
    {filia,cerebella,peacock,parasoul,msfortune,painwheel,intro,reference,netplay}-moves-test
ctest --test-dir "$build" --output-on-failure -R '^((filia|cerebella|peacock|parasoul|msfortune|painwheel|intro|reference|netplay)-moves|netplay-online)$'
