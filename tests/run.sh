#!/bin/bash
# Local and CI entry point. macOS only: the unpacker uses ditto and bsdtar.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [ "$(uname -s)" != "Darwin" ]; then
  echo "These tests need macOS (ditto and bsdtar)." >&2
  exit 1
fi

bash -n bin/unpack-asice
bash -n install.sh
python3 scripts/build_workflow.py --check
plutil -lint "Unpack ASiC-E.workflow/Contents/Info.plist"
plutil -lint "Unpack ASiC-E.workflow/Contents/document.wflow"
python3 tests/unpack_test.py
