#!/usr/bin/env bash
# SVG の図を PNG にして、見た目を確かめる。使い方: scripts/render-svg.sh <出力先のフォルダ> <図.svg>...
# Chrome（なければ Chromium）の画面なしモードで描く。暗い背景にも置いて、両方を 1 枚に並べる
set -euo pipefail
out="$1"
shift
mkdir -p "$out"
chrome="${CHROME:-}"
for candidate in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" google-chrome chromium chromium-browser; do
  [ -n "$chrome" ] && break
  if command -v "$candidate" >/dev/null 2>&1 || [ -x "$candidate" ]; then chrome="$candidate"; fi
done
[ -n "$chrome" ] || { echo "Chrome が見つかりません。CHROME=<パス> で指定してください" >&2; exit 1; }
# 開いている Chrome とぶつからないよう、使い捨てのプロフィールで動かす
profile="$(mktemp -d)"
trap 'rm -rf "$profile"' EXIT
for svg in "$@"; do
  abs="$(cd "$(dirname "$svg")" && pwd)/$(basename "$svg")"
  read -r width height < <(sed -n 's/.*viewBox="0 0 \([0-9.]*\) \([0-9.]*\)".*/\1 \2/p' "$abs" | head -1)
  page="$out/$(basename "$svg" .svg).html"
  cat >"$page" <<HTML
<!doctype html><meta charset="utf-8"><style>body{margin:0;display:flex;flex-direction:column;gap:24px;padding:24px;background:#fff}div{padding:24px;background:#0d1117}</style>
<img src="file://$abs" width="$width"><div><img src="file://$abs" width="$width"></div>
HTML
  "$chrome" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --user-data-dir="$profile" --no-first-run \
    --window-size="$((${width%.*} + 96)),$((${height%.*} * 2 + 120))" \
    --screenshot="$out/$(basename "$svg" .svg).png" "file://$page" >/dev/null 2>&1
  echo "$out/$(basename "$svg" .svg).png"
done
