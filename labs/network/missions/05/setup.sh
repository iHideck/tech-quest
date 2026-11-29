#!/usr/bin/env bash
# guest と town をつなぎ、town に DNS サーバーと古い店・新しい店を起こす。DNS は古い店を指したままにしておく
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/network/lib/netns.sh
source "$LABS_DIR/network/lib/netns.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret" "$secret/old" "$secret/new"
net="10.55.$((1 + RANDOM % 254))"
new="$net.$((100 + RANDOM % 100))"
word="$(openssl rand -hex 4)"
echo "$new" >"$secret/new-ip"
echo "$word" >"$secret/word"
printf '<!doctype html>\n<meta charset="utf-8">\n<h1>閉店しました</h1>\n<p>ラボ商店は、町（town）の中の別のアドレスへ引っ越しました。</p>\n' >"$secret/old/index.html"
printf '<!doctype html>\n<meta charset="utf-8">\n<h1>ラボ商店へようこそ</h1>\n<p>合言葉: %s</p>\n' "$word" >"$secret/new/index.html"

netns_fresh guest town
veth_link guest eth0 town eth0
ip -n guest addr add "$net.10/24" dev eth0
for ip in "$net.53" "$net.80" "$new"; do
  ip -n town addr add "$ip/24" dev eth0
done
mkdir -p /etc/netns/guest
echo "nameserver $net.53" >/etc/netns/guest/resolv.conf

netns_daemon town python3 -m http.server 80 --bind "$net.80" --directory "$secret/old"
netns_daemon town python3 -m http.server 80 --bind "$new" --directory "$secret/new"
cat >"$WORK_DIR/dnsmasq.conf" <<CONF
# town の DNS サーバー（dnsmasq）の設定
listen-address=$net.53
bind-interfaces
no-resolv
no-hosts
pid-file=$WORK_DIR/dnsmasq.pid
address=/shop.lab/$net.80
CONF
ip netns exec town dnsmasq -C "$WORK_DIR/dnsmasq.conf"
wait_tcp town "$net.80:80"
wait_tcp town "$new:80"

cat >"$WORK_DIR/order.txt" <<ORDER
🏪 指令
ラボ商店が、町（town）の中の別のアドレスへ引っ越した。
ところが guest（$net.10）から http://shop.lab/ を開くと、まだ古い店が出てしまう。
town の DNS サーバー（dnsmasq。設定はこのフォルダの dnsmasq.conf）を直して、
shop.lab で新しい店のページが出るようにせよ。/etc/hosts に書くのはなし。
ORDER
chown "$LAB_USER:$LAB_USER" "$WORK_DIR/order.txt" "$WORK_DIR/dnsmasq.conf"
