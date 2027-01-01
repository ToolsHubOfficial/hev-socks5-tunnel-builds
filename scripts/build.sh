#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RID="${1:?usage: build.sh RID SHA TAG}"
SHA="${2:?missing SHA}"
TAG="${3:?missing tag}"
SRC="$ROOT/hev-socks5-tunnel"
OUT="$ROOT/dist"
mkdir -p "$OUT"
if [[ ! -d "$SRC/.git" ]]; then
  git clone --recursive https://github.com/heiher/hev-socks5-tunnel.git "$SRC"
fi
git -C "$SRC" fetch origin --tags
git -C "$SRC" checkout --detach "$SHA"
git -C "$SRC" submodule sync --recursive
git -C "$SRC" submodule update --init --recursive
cd "$SRC"
case "$RID" in
  apple)
    bash build-apple.sh
    python3 "$ROOT/scripts/package.py" --source "$SRC" --rid apple --output "$OUT" --sha "$SHA" --tag "$TAG" --apple
    ;;
  linux-*|freebsd-*|osx-*)
    make clean
    make -j2 exec
    mkdir -p "$ROOT/build/$RID"
    cp bin/hev-socks5-tunnel "$ROOT/build/$RID/"
    make clean
    make -j2 shared
    python3 "$ROOT/scripts/package.py" --source "$SRC" --rid "$RID" --output "$OUT" --sha "$SHA" --tag "$TAG"
    ;;
  android)
    : "${ANDROID_NDK_HOME:?set ANDROID_NDK_HOME}"
    "$ANDROID_NDK_HOME/ndk-build" -j2 NDK_PROJECT_PATH="$SRC" APP_BUILD_SCRIPT="$SRC/Android.mk" NDK_APPLICATION_MK="$SRC/Application.mk"
    python3 "$ROOT/scripts/package.py" --source "$SRC" --rid android --output "$OUT" --sha "$SHA" --tag "$TAG" --android
    ;;
  *) echo "Unsupported RID: $RID" >&2; exit 2;;
esac
