#!/bin/bash
# Guided setup for macOS. Run: bash scripts/setup_mac.sh
# Installs into ~/Library/Application Support/FL-Codex. Needs no admin password, Homebrew or Xcode.
set -euo pipefail
[ "$(uname)" = Darwin ] || { echo "Use setup_windows.cmd on Windows."; exit 1; }
here="$(cd "$(dirname "$0")" && pwd)"
state="$HOME/Library/Application Support/FL-Codex"
python="$state/env/bin/python"
version=0.14.0
mkdir -p "$state/bin"

if [ "${1:-}" != --check ] && [ "${1:-}" != --remove ]; then
  uv="$(command -v uv || true)"
  [ -n "$uv" ] || uv="$state/bin/uv"
  if [ ! -x "$uv" ]; then
    case "$(uname -m)" in
      arm64) target=aarch64-apple-darwin; sum=9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1 ;;
      *) target=x86_64-apple-darwin; sum=07fdb9ee2c47f75a690aa112499a47795d16f4d4c6003e1fb039d129a7f75f45 ;;
    esac
    echo "Downloading uv $version (installs Python)..."
    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' EXIT
    curl -fsSL -o "$tmp/uv.tar.gz" "https://github.com/astral-sh/uv/releases/download/$version/uv-$target.tar.gz"
    echo "$sum  $tmp/uv.tar.gz" | shasum -a 256 -c - >/dev/null || { echo "Download check failed. Nothing was installed."; exit 1; }
    tar -xzf "$tmp/uv.tar.gz" -C "$tmp"
    mv "$tmp/uv-$target/uv" "$uv"
  fi
  export UV_PYTHON_INSTALL_DIR="$state/python"
  [ -x "$python" ] || "$uv" venv --quiet --python 3.12 "$state/env"
  echo "Installing audio and MIDI tools..."
  "$uv" pip install --quiet --python "$python" -r "$here/requirements.txt" -r "$here/setup-requirements.txt"
elif [ ! -x "$python" ]; then
  echo "Run setup first: bash scripts/setup_mac.sh"; exit 1
fi
exec "$python" -B "$here/guided_setup.py" "$@"
