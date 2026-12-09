#!/bin/bash
# Installs the "Rozbaliť ASiCE" Finder Quick Action into ~/Library/Services.
set -euo pipefail

NAME="Rozbaliť ASiCE.workflow"
SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$SRC_DIR/$NAME"
DEST_DIR="$HOME/Library/Services"
DEST="$DEST_DIR/$NAME"

if [ ! -d "$SRC" ]; then
  echo "Cannot find \"$NAME\" next to install.sh." >&2
  exit 1
fi

mkdir -p "$DEST_DIR"

if [ -e "$DEST" ]; then
  BACKUP="$DEST_DIR/$NAME.backup-$(date +%Y%m%d-%H%M%S)"
  mv "$DEST" "$BACKUP"
  echo "Existing copy moved to: $BACKUP"
fi

/usr/bin/ditto "$SRC" "$DEST"
# Remove the quarantine flag so macOS does not block the downloaded workflow.
/usr/bin/xattr -dr com.apple.quarantine "$DEST" 2>/dev/null || true

echo "Installed: $DEST"
echo "In Finder, right-click an .asice file and choose Quick Actions > Rozbaliť ASiCE."
echo "If it does not appear yet, log out and back in, or run: /System/Library/CoreServices/pbs -flush"
