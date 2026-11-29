#!/usr/bin/env bash
# house と visitor をつなぎ、visitor が house のポートを 1 秒ごとにノックし続けるようにする。ポートと合言葉は毎回変わる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/network/lib/netns.sh
source "$LABS_DIR/network/lib/netns.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
net="10.44.$((1 + RANDOM % 254))"
port="$(shuf -i 2000-9999 -n 1)"
echo "合言葉: $(openssl rand -hex 4)" >"$secret/word"

netns_fresh house visitor
veth_link house eth0 visitor eth0
ip -n house addr add "$net.80/24" dev eth0
ip -n visitor addr add "$net.200/24" dev eth0

cat >"$secret/knock.sh" <<KNOCK
while true; do
  nc -N -w 1 $net.80 $port <"$secret/word"
  sleep 1
done
KNOCK
netns_daemon visitor bash "$secret/knock.sh"

cat >"$WORK_DIR/order.txt" <<ORDER
🚪 指令
house（$net.80）のドアを、visitor（$net.200）がノックし続けている。
何番のポート（ドア）がノックされているかを突き止め、house でそのポートを開けて待ち受けよ。
visitor が渡してくる言葉を、このフォルダの received.txt に保存すればクリア。
ORDER
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
