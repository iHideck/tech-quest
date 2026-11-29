#!/usr/bin/env bash
# 合言葉入りのパスを決めて、指令書を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
path="/himitsu/$(openssl rand -hex 4).html"
echo "$path" >"$secret/path"

cat >"$WORK_DIR/order.txt" <<ORDER
🕵️ 指令
web サーバーの $path に、HTTP の要求が届くようすを捕まえよ。
捕まえたパケットは、このフォルダの capture.pcap に保存すること。
（そのページは無いので 404 Not Found が返ってくるが、それでかまわない）
ORDER
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
