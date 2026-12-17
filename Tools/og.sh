#!/bin/sh
# Tools/og.sh — assets/og.png, the picture a link to mintacafe.com shows when it's shared (og:image, 1200 × 630):
# Tools/og.html, drawn by Chrome without a window. Again whenever the receipt, its price or the brand changes.
# Chrome: with --disable-features=MacAppCodeSignClone, and it closes by itself after the picture (never killed:
# each one killed leaves a copy of itself in /private/var/folders until the Mac restarts).
cd "$(dirname "$0")/.." || exit 1
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE=$(mktemp -d "${TMPDIR:-/tmp}/og-chrome.XXXXXX")
"$CHROME" --headless --disable-features=MacAppCodeSignClone --user-data-dir="$PROFILE" --no-first-run \
  --hide-scrollbars --force-device-scale-factor=1 --window-size=1200,630 --virtual-time-budget=3000 \
  --blink-settings=preferredColorScheme=1 \
  --screenshot="$PWD/assets/og.png" "file://$PWD/Tools/og.html?lang=en&store=ES" 2>/dev/null
rm -rf "$PROFILE"
sips -g pixelWidth -g pixelHeight assets/og.png | tail -2
