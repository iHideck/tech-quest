#!/usr/bin/env bash
# 毎回ちがうサブネットを決めて、指令書を置く。前に作った red と blue は消す
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/network/lib/netns.sh
source "$LABS_DIR/network/lib/netns.sh"

reset_workdir
netns_remove red blue
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"

prefix=$((26 + RANDOM % 4))
size=$((1 << (32 - prefix)))
base="10.$((20 + RANDOM % 10)).$((RANDOM % 256))"
start=$(((RANDOM % (256 / size)) * size))
echo "$base.$start/$prefix" >"$secret/subnet"
echo "$base.$((start + 1))/$prefix" >"$secret/red"
echo "$base.$((start + size - 2))/$prefix" >"$secret/blue"

cat >"$WORK_DIR/order.txt" <<ORDER
🖧 指令
サブネット $base.$start/$prefix の中で、red と blue という 2 台の PC（netns）をつなげ。
- red には、このサブネットで使えるアドレスのうち、一番小さいものを付ける
- blue には、このサブネットで使えるアドレスのうち、一番大きいものを付ける
- アドレスには /$prefix を付けること
red から blue へ ping が届けばクリア。
ORDER
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
