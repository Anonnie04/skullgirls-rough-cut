#!/usr/bin/env bash
# Keep the game, TLS transport and compatibility signature on the same CMake path as releases.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
build=${BUILD_DIR:-build-linux}
cmake -S . -B "$build" -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build "$build" --parallel "${BUILD_JOBS:-2}" --target \
    skullgirls-main-menu skullgirls-gfs skullgirls-sprite skullgirls-rle \
    foit-script-test runtime-data-test stage-scene-test hud-portrait-test stage-select-test audio-data-test \
    netplay-test netplay-protocol-test netplay-tcp-peer netplay-lobby-client-test
ctest --test-dir "$build" --output-on-failure -R '^(foit-script|runtime-data|stage-scene|hud-portrait|stage-select|audio-data|netplay|netplay-protocol|netplay-host|netplay-lobby|netplay-lobby-client)$'
cp "$build"/skullgirls-{gfs,sprite,rle} runtime/
echo 'Launch the native preview with ./runtime/skullgirls-main-menu'
