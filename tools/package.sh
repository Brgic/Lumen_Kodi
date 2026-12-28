#!/bin/bash
# Packt skin.lumen als installierbare Kodi-ZIP (Texturen gebündelt in Textures.xbt).
# Braucht: zip und kodi-TexturePacker (Ubuntu: apt install kodi-tools-texturepacker)
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=$(grep -m1 -oP '<addon id="skin.lumen" version="\K[^"]+' skin.lumen/addon.xml)
OUT="$PWD/skin.lumen-$VERSION.zip"
[ ! -e "$OUT" ] || { echo "$OUT gibt es schon"; exit 1; }
W=$(mktemp -d)
mkdir -p "$W/skin.lumen/media"
tar -C skin.lumen --exclude=./media -cf - . | tar -C "$W/skin.lumen" -xf -
PACKER=$(command -v kodi-TexturePacker || command -v TexturePacker)
"$PACKER" -dupecheck -input "$PWD/skin.lumen/media" -output "$W/skin.lumen/media/Textures.xbt" >/dev/null
test -s "$W/skin.lumen/media/Textures.xbt"
(cd "$W" && zip -qr "$OUT" skin.lumen)
echo "$OUT"
