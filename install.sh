#!/bin/bash
# Install the Unpack ASiC-E Finder Quick Action into ~/Library/Services.
set -euo pipefail

if [ "$(uname -s)" != "Darwin" ]; then
  echo "Unpack ASiC-E is a macOS Quick Action." >&2
  exit 1
fi

NAME="Unpack ASiC-E.workflow"
OLD_NAME="Rozbaliť ASiCE.workflow"
SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$SRC_DIR/$NAME"
DEST_DIR="$HOME/Library/Services"
DEST="$DEST_DIR/$NAME"

if [ ! -d "$SRC" ]; then
  echo "Cannot find \"$NAME\" next to install.sh." >&2
  echo "From a git checkout, run: python3 scripts/build_workflow.py" >&2
  exit 1
fi

mkdir -p "$DEST_DIR"

# The first published copy used a Slovak menu name. Move it aside so Finder
# does not keep offering both.
OLD="$DEST_DIR/$OLD_NAME"
if [ -e "$OLD" ]; then
  BACKUP="$DEST_DIR/$OLD_NAME.backup-$(date +%Y%m%d-%H%M%S)"
  mv "$OLD" "$BACKUP"
  echo "Moved the previous Quick Action aside: $BACKUP"
fi

if [ -e "$DEST" ]; then
  BACKUP="$DEST_DIR/$NAME.backup-$(date +%Y%m%d-%H%M%S)"
  mv "$DEST" "$BACKUP"
  echo "Existing copy moved to: $BACKUP"
fi

/usr/bin/ditto "$SRC" "$DEST"
# A workflow downloaded from the internet is quarantined. Clear that on the
# installed copy so Finder is willing to run it.
/usr/bin/xattr -dr com.apple.quarantine "$DEST" 2>/dev/null || true

if [ -x /System/Library/CoreServices/pbs ]; then
  /System/Library/CoreServices/pbs -flush >/dev/null 2>&1 || true
fi

echo "Installed: $DEST"
echo "In Finder, right-click an .asice file and choose Quick Actions > Unpack ASiC-E."
echo "If it does not appear yet, look under Quick Actions > Customize, or log out and back in."
