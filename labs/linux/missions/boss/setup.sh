#!/usr/bin/env bash
# 小さなお店（Web アプリ）を、3 か所わざと壊して置く
#   1. 8MB の小さなディスク（tmpfs）を、デバッグのログでいっぱいにする
#   2. 設定ファイルを root のものにして、お店（learner）が読めないようにする
#   3. 古いお店と、それを起こし直す見張り係（どちらも root）に、お店のポートを使わせておく
# ポートと、本日のおすすめの合言葉は、毎回変わる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

state="/var/lib/lab/$MISSION_ID"
keeper=/usr/local/sbin/old-shop-keeper
old=/opt/old-shop

pkill -KILL -x old-shop-keeper || true
pkill -KILL -f -- "--directory $old" || true
pkill -KILL -f -- "--directory $WORK_DIR/public" || true
# 学ぶ人のシェルが /srv/shop の中にいても外せるよう、lazy で外す
if mountpoint -q "$WORK_DIR"; then umount -l "$WORK_DIR"; fi
reset_workdir
rm -rf "$state" "$old"
install -d -m 700 "$state"

port=$((8100 + RANDOM % 800))
code="$(openssl rand -hex 3)"
tea="$(shuf -n 1 -e 抹茶ラテ ほうじ茶 玄米茶 煎茶 和紅茶)"
echo "$port" >"$state/port"
echo "$code" >"$state/code"

mount -t tmpfs -o "size=8m,mode=755,uid=$(id -u "$LAB_USER"),gid=$(id -g "$LAB_USER")" shop "$WORK_DIR"
cd "$WORK_DIR"
install -m 755 "$MISSION_DIR/start.sh" start.sh
mkdir public logs
cat >shop.conf <<EOF
# 小さなお茶屋の設定
port=$port
message=本日のおすすめは ${tea}（合言葉 $code）
EOF
cp shop.conf "$state/shop.conf"
echo '<!doctype html><meta charset="utf-8"><title>準備中</title><p>準備中です</p>' >public/index.html
: >logs/app.log
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"

chown root:root shop.conf
chmod 600 shop.conf
# app.log を空のままにしておくと、start.sh が 1 行目を書くときに、新しい場所が要って失敗する
yes "$(date '+%F %T') DEBUG cache miss: /products/tea" >logs/debug.log 2>/dev/null || true
chown "$LAB_USER:$LAB_USER" logs/debug.log

install -d -m 755 "$old"
cat >"$old/index.html" <<'EOF'
<!doctype html>
<meta charset="utf-8">
<title>メンテナンス中</title>
<h1>🚧 メンテナンス中</h1>
<p>古いお店のページです</p>
EOF
cat >"$keeper" <<'EOF'
#!/bin/bash
# 古いお店を見張り、止まったら 1 秒後に起こし直す
while true; do
  python3 -m http.server "$1" --bind 127.0.0.1 --directory "$2" >/dev/null 2>&1
  sleep 1
done
EOF
chmod 755 "$keeper"
setsid -f "$keeper" "$port" "$old" >/dev/null 2>&1 </dev/null
for _ in $(seq 50); do
  curl -fs --max-time 1 "http://127.0.0.1:$port/" >/dev/null && exit 0
  sleep 0.1
done
fail "古いお店を起こせませんでした"
