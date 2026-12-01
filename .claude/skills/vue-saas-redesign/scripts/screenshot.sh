#!/bin/bash
# Take a screenshot of a URL with headless Chrome.
# Usage: screenshot.sh <url> <output.png> [width=1440] [height=900] [wait_ms=4000]
#
# - Waits wait_ms of virtual time so a Vue SPA can mount and fetch its data.
# - Widths below 500px (phones) are handled specially: new headless Chrome has a
#   500px minimum window width, so a 390px request would silently lay the page
#   out at 500px. Instead we load the page in an iframe of the exact width,
#   centred in a 500px window, and crop the result back to width x height.
# - CSS transitions are frozen mid-way under virtual time; if a shot shows a
#   half-open drawer, disable transitions for that capture (see
#   references/verification.md).
set -euo pipefail

URL="${1:?url required}"
OUT="${2:?output path required}"
WIDTH="${3:-1440}"
HEIGHT="${4:-900}"
WAIT="${5:-4000}"

CHROME=""
for candidate in \
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "/Applications/Chromium.app/Contents/MacOS/Chromium" \
  "$(command -v google-chrome 2>/dev/null || true)" \
  "$(command -v chromium 2>/dev/null || true)" \
  "$(command -v chromium-browser 2>/dev/null || true)"; do
  if [ -n "$candidate" ] && [ -x "$candidate" ]; then CHROME="$candidate"; break; fi
done

if [ -z "$CHROME" ]; then
  echo "No Chrome/Chromium found; skipping screenshot" >&2
  exit 2
fi

# A throwaway profile keeps the user's real browser profile untouched
WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT

shoot() { # <target-url> <window-width> <window-height> <out>
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --no-first-run \
    --user-data-dir="$WORK_DIR/profile" \
    --window-size="$2,$3" \
    --virtual-time-budget="$WAIT" \
    --screenshot="$4" "$1" >/dev/null 2>&1
}

MIN_WIDTH=500
if [ "$WIDTH" -ge "$MIN_WIDTH" ]; then
  shoot "$URL" "$WIDTH" "$HEIGHT" "$OUT"
else
  # Centre the iframe: cropping tools reliably crop around the centre, while
  # offset-based cropping (e.g. sips --cropOffset) is ignored on some macOS versions.
  if [[ "$URL" == *"__shot.html"* ]]; then
    # The verification helper (references/verification.md) already wraps the app
    # in an iframe; it sizes and centres that iframe itself from ?w=. Nesting it in
    # a second file:// wrapper breaks its clicks, so pass the width through instead.
    case "$URL" in *\?*) SEP='&' ;; *) SEP='?' ;; esac
    shoot "${URL}${SEP}w=${WIDTH}" "$MIN_WIDTH" "$HEIGHT" "$WORK_DIR/full.png"
  else
    PAD=$(( (MIN_WIDTH - WIDTH) / 2 ))
    cat > "$WORK_DIR/frame.html" <<EOF
<!doctype html><html><body style="margin:0;background:#fff">
<iframe src="$URL" style="border:0;display:block;margin-left:${PAD}px;width:${WIDTH}px;height:${HEIGHT}px"></iframe>
</body></html>
EOF
    shoot "file://$WORK_DIR/frame.html" "$MIN_WIDTH" "$HEIGHT" "$WORK_DIR/full.png"
  fi
  if command -v sips >/dev/null 2>&1; then
    sips -c "$HEIGHT" "$WIDTH" "$WORK_DIR/full.png" --out "$OUT" >/dev/null
  elif command -v convert >/dev/null 2>&1; then
    convert "$WORK_DIR/full.png" -gravity center -crop "${WIDTH}x${HEIGHT}+0+0" +repage "$OUT"
  else
    cp "$WORK_DIR/full.png" "$OUT"
    echo "No sips/ImageMagick to crop; saved ${MIN_WIDTH}px-wide image with the ${WIDTH}px page centred" >&2
  fi
fi

echo "$OUT"
