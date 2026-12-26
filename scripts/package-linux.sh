#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
version=${1:-0.1.0-preview.11}
build=${2:-$root/build-release-linux}
output=${3:-$root/build-release-linux-packages}
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+(-[a-z0-9.]+)?$ ]] || { echo 'Invalid release version' >&2; exit 1; }
[[ $(uname -m) == x86_64 ]] || { echo 'This package targets Linux x86_64.' >&2; exit 1; }
[[ -x $build/skullgirls-main-menu ]] || { echo 'Build the Linux Release executable first.' >&2; exit 1; }
mkdir -p -- "$output"
output=$(cd -- "$output" && pwd -P)
appdir="$output/Skullgirls-Rough-Cut-$version.AppDir"
mkdir -- "$appdir" # Refuse to overwrite an existing payload.
tools="$output/tools"
mkdir -p -- "$tools"
download() {
    local name=$1 url=$2 digest=$3
    if [[ ! -f $tools/$name ]]; then
        curl --fail --location --retry 3 --output "$tools/$name.download" "$url"
        printf '%s  %s\n' "$digest" "$tools/$name.download" | sha256sum --check --status
        mv -- "$tools/$name.download" "$tools/$name"
    fi
    printf '%s  %s\n' "$digest" "$tools/$name" | sha256sum --check --status
    chmod +x -- "$tools/$name"
}
download linuxdeploy.AppImage \
    https://github.com/linuxdeploy/linuxdeploy/releases/download/1-alpha-20251107-1/linuxdeploy-x86_64.AppImage \
    c20cd71e3a4e3b80c3483cef793cda3f4e990aca14014d23c544ca3ce1270b4d
download appimagetool.AppImage \
    https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage \
    ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0
download runtime-x86_64 \
    https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-x86_64 \
    2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d
download runtime-LICENSE \
    https://raw.githubusercontent.com/AppImage/type2-runtime/20251108/LICENSE \
    aa154fc9070614bbe7921f89db11efd1dba7a1f3a41685958110e2230f9c0ca1

# Extract build tools so packaging does not require a FUSE device in CI.
for tool in linuxdeploy appimagetool; do
    mkdir -p -- "$tools/$tool"
    (cd -- "$tools/$tool"; "../$tool.AppImage" --appimage-extract >/dev/null)
done
faudio=$(ldconfig -p | awk '/libFAudio.so.0 .*x86-64/ && !found { print $NF; found=1 }')
[[ -n $faudio && -f $faudio ]] || { echo 'Install libfaudio0 before packaging.' >&2; exit 1; }
"$tools/linuxdeploy/squashfs-root/AppRun" --appdir "$appdir" \
    --executable "$build/skullgirls-main-menu" --library "$faudio" \
    --library "$(g++ -print-file-name=libstdc++.so.6)" \
    --desktop-file "$root/packaging/linux/skullgirls-rough-cut.desktop" \
    --icon-file "$root/packaging/linux/skullgirls-rough-cut.svg"
if [[ -e $appdir/AppRun || -L $appdir/AppRun ]]; then rm -- "$appdir/AppRun"; fi
install -m 755 "$root/packaging/linux/AppRun" "$appdir/AppRun"
share="$appdir/usr/share/skullgirls-rough-cut"
mkdir -p -- "$share/licenses"
printf '%s\n' "$version" > "$share/VERSION"
install -m 644 "$root/packaging/linux/README.txt" "$share/README.txt"
install -m 644 "$root/third_party/ggpo/LICENSE" "$share/licenses/GGPO.txt"
install -m 644 "$root/third_party/lua/COPYRIGHT" "$share/licenses/Lua.txt"
install -m 644 "$root/COMPLETION_CHECKLIST.md" "$share/COMPLETION_CHECKLIST.md"
install -m 644 "$root/src/third_party/FAudio.h" "$share/licenses/FAudio-header.txt"
install -m 644 "$tools/runtime-LICENSE" "$share/licenses/AppImage-runtime.txt"
# Preserve the distribution's copyright/license notices for bundled libraries.
while IFS= read -r -d '' library; do
    owner=$(dpkg-query -S "*/$(basename -- "$library")" 2>/dev/null | head -n 1 | cut -d: -f1 || true)
    if [[ -n $owner && -f /usr/share/doc/$owner/copyright ]]; then
        install -m 644 "/usr/share/doc/$owner/copyright" "$share/licenses/$owner-copyright.txt"
    else
        echo "Cannot find redistribution notices for $(basename -- "$library")." >&2; exit 1
    fi
done < <(find "$appdir/usr/lib" -type f -print0)
cp -a /usr/share/common-licenses "$share/licenses/common-licenses"
if find "$appdir" -type f \( -iname '*.gfs' -o -iname '*.gbs' -o -iname '*.dds' -o -iname '*.foit' -o -iname '*.art' -o -iname '*.exe' \) -print -quit | grep -q .; then
    echo 'Original game content or a Windows executable was found in the payload.' >&2; exit 1
fi
desktop-file-validate "$appdir/skullgirls-rough-cut.desktop"
artifact="$output/Skullgirls-Rough-Cut-$version-linux-x86_64.AppImage"
ARCH=x86_64 VERSION="$version" "$tools/appimagetool/squashfs-root/AppRun" \
    --no-appstream --runtime-file "$tools/runtime-x86_64" "$appdir" "$artifact"
chmod +x -- "$artifact"
(cd -- "$output"; sha256sum "$(basename -- "$artifact")" > SHA256SUMS.txt)
printf 'Built %s\n' "$artifact"
