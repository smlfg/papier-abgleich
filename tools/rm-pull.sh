#!/usr/bin/env bash
# rm-pull.sh "<notebook name>" [outdir]
# Pulls one notebook live from the reMarkable over USB (SSH 10.11.99.1)
# and renders every page to SVG + PNG for the agent to read.
#
# One-time setup (tested on reMarkable Paper Pro, firmware 20261009073202, USB cable):
#   - tablet plugged in and unlocked: tablet 10.11.99.1, this machine 10.11.99.2, SSH port 22
#   - ssh-copy-id root@10.11.99.1  (password: tablet -> Settings -> Help -> Copyrights and licenses)
#   - uv tool install rmc          (rmc 0.3.0 renders .rm -> svg)
#   - Chrome/Chromium for the PNG
#
# Env: RM_HOST=root@10.11.99.1   CHROME=/path/to/chrome   RMC=/path/to/rmc
set -euo pipefail

usage() {
  cat <<'USAGE'
usage: rm-pull.sh "<notebook name>" [outdir]

Pulls one notebook live from the reMarkable over USB/SSH and renders every
page as SVG and PNG. The PNG is what build.py expects as notiz.png.

  "<notebook name>"  visibleName of the notebook on the tablet
  [outdir]           target folder (default: ./papier-pulls/<name>)

Env:
  RM_HOST            ssh target (default root@10.11.99.1)
  CHROME             Chrome/Chromium (default: auto-detected)
  RMC                rmc binary (default: auto-detected)
USAGE
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
esac

NAME="${1:?usage: rm-pull.sh \"<notebook name>\" [outdir]}"
OUT="${2:-$PWD/papier-pulls/$(echo "$NAME" | tr ' /' '__')}"
HOST="${RM_HOST:-root@10.11.99.1}"
XO=/home/root/.local/share/remarkable/xochitl
SSH=(ssh -o BatchMode=yes -o ConnectTimeout=5 "$HOST")

# rmc: PATH first, then the usual uv/pipx spots (uv tool install rmc)
find_rmc() {
  [ -n "${RMC:-}" ] && { echo "$RMC"; return; }
  command -v rmc >/dev/null 2>&1 && { command -v rmc; return; }
  for c in "$HOME/.local/bin/rmc" "$HOME/.cargo/bin/rmc"; do
    [ -x "$c" ] && { echo "$c"; return; }
  done
}

# Chrome: CHROME=, then Linux names, then the macOS app bundle (Issue #1)
find_chrome() {
  [ -n "${CHROME:-}" ] && { echo "$CHROME"; return; }
  for c in google-chrome chromium chromium-browser; do
    command -v "$c" >/dev/null 2>&1 && { command -v "$c"; return; }
  done
  for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
           "/Applications/Chromium.app/Contents/MacOS/Chromium"; do
    [ -x "$c" ] && { echo "$c"; return; }
  done
}

RMC="$(find_rmc)"
[ -n "$RMC" ] || { echo "rmc not found. Install it with: uv tool install rmc" >&2; exit 1; }
CHROME="$(find_chrome)"
[ -n "$CHROME" ] || { echo "Chrome not found. Set CHROME=/path/to/chrome" >&2; exit 1; }

ID=$("${SSH[@]}" "cd $XO && grep -l '\"visibleName\": *\"$NAME\"' *.metadata | xargs -r ls -t | head -n 1" | sed 's/\.metadata$//')
[ -n "$ID" ] || { echo "Notebook '$NAME' not found on tablet" >&2; exit 1; }

mkdir -p "$OUT/raw"
rm -f "$OUT"/page-*.svg "$OUT"/page-*.png
"${SSH[@]}" "cd $XO && tar cf - $ID.content $ID.metadata $ID" | tar xf - -C "$OUT/raw"

# Page order from .content (v2 cPages or legacy pages array)
python3 -I - "$OUT/raw/$ID.content" > "$OUT/raw/order.txt" <<'PY'
import json, sys
c = json.load(open(sys.argv[1], encoding="utf-8"))
if "cPages" in c:
    for p in c["cPages"]["pages"]:
        if not p.get("deleted"):
            print(p["id"])
else:
    print("\n".join(c.get("pages", [])))
PY

i=0
FAILED=0
while read -r PID; do
  i=$((i+1)); RM="$OUT/raw/$ID/$PID.rm"; N=$(printf "%02d" $i)
  [ -f "$RM" ] || { echo "page $N: empty (no strokes)"; continue; }
  "$RMC" -t svg -o "$OUT/page-$N.svg" "$RM" 2>/dev/null || { echo "page $N: rmc failed" >&2; FAILED=$((FAILED+1)); continue; }
  # rmc's viewBox clips strokes left of the page origin: pad it and scale to window width
  python3 -I - "$OUT/page-$N.svg" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', s)
if not m:
    sys.exit(0)  # no viewBox found: keep rmc's SVG as it is
x, y, w, h = map(float, m.groups()); pad = w * 0.5
vb = f'viewBox="{x-pad} {y} {w+2*pad} {h}"'
new, n = re.subn(r'<svg ([^>]*?)height="[^"]*" width="[^"]*" viewBox="[^"]*"', rf'<svg \1width="1404" {vb}', s, count=1)
if n:
    open(p, "w", encoding="utf-8").write(new)
PY
  "$CHROME" --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=1404,1872 \
    --default-background-color=ffffffff --screenshot="$OUT/page-$N.png" "file://$(cd "$OUT" && pwd)/page-$N.svg" >/dev/null 2>&1 || true
  if [ ! -s "$OUT/page-$N.png" ]; then
    echo "page $N: chrome produced no png" >&2; FAILED=$((FAILED+1)); rm -f "$OUT/page-$N.png"; continue
  fi
  echo "page $N: $(wc -c < "$OUT/page-$N.png" | tr -d ' ') bytes png"
done < "$OUT/raw/order.txt"

echo "OUT=$OUT  ID=$ID  pages=$i"
echo "For build.py: cp \"$OUT/page-01.png\" mein-projekt/notiz.png"
[ "$FAILED" -eq 0 ] || { echo "$FAILED page(s) failed" >&2; exit 1; }
