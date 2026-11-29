#!/bin/bash
# 小さなお茶屋（Web のお店）を開く。設定は shop.conf、ページは public/、記録は logs/
set -o pipefail
cd "$(dirname "$0")" || exit 1

echo "$(date '+%F %T') 開店の準備を始めます" >>logs/app.log || exit 1
port=$(grep '^port=' shop.conf | cut -d= -f2) || exit 1
message=$(grep '^message=' shop.conf | cut -d= -f2) || exit 1

if curl -fs --max-time 2 "http://127.0.0.1:${port}/" | grep -qF "$message"; then
  echo "もう開いています: http://127.0.0.1:${port}/"
  exit 0
fi

cat >public/index.html <<HTML || exit 1
<!doctype html>
<meta charset="utf-8">
<title>小さなお茶屋</title>
<h1>🍵 小さなお茶屋</h1>
<p>${message}</p>
HTML

nohup python3 -m http.server "$port" --bind 127.0.0.1 --directory "$PWD/public" >>logs/app.log 2>&1 &
server=$!
for _ in 1 2 3 4 5 6 7 8 9 10; do
  sleep 0.5
  kill -0 "$server" 2>/dev/null || break
  if curl -fs --max-time 2 "http://127.0.0.1:${port}/" | grep -qF "$message"; then
    echo "開店しました: http://127.0.0.1:${port}/"
    exit 0
  fi
done
echo "開店できませんでした。logs/app.log の終わり:" >&2
tail -n 2 logs/app.log >&2
exit 1
