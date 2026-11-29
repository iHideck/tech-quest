#!/usr/bin/env bash
# 社内ネットワーク（desk ─ gate ─ api）を作り、わざと 4 か所を壊しておく。API の合言葉は毎回変わる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/network/lib/netns.sh
source "$LABS_DIR/network/lib/netns.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret" "$secret/www"
word="$(openssl rand -hex 4)"
echo "$word" >"$secret/word"
printf '{"service": "api", "status": "ok", "word": "%s"}\n' "$word" >"$secret/www/status"

netns_fresh desk gate api
veth_link desk eth0 gate lan
veth_link api eth0 gate srv
ip -n gate addr add 192.168.50.1/24 dev lan
ip -n gate addr add 10.99.0.1/24 dev srv
ip netns exec gate sysctl -qw net.ipv4.ip_forward=1
mkdir -p /etc/netns/desk
echo "nameserver 192.168.50.1" >/etc/netns/desk/resolv.conf

# 故障 1: desk のマスクが /29 で、ゲートウェイが同じネットワークの外になる。そのためデフォルトルートも無い
ip -n desk addr add 192.168.50.10/29 dev eth0
# 故障 2: api にデフォルトルートが無く、desk への返事が帰れない
ip -n api addr add 10.99.0.20/24 dev eth0
# 故障 3: gate が 8080 番への中継を捨てる
ip netns exec gate iptables -A FORWARD -p tcp --dport 8080 -j DROP
# 故障 4: DNS の記録が 10.99.0.20 ではなく 10.99.0.2 になっている
cat >"$WORK_DIR/gate-dns.conf" <<CONF
# gate の DNS サーバー（dnsmasq）の設定。社内の名前を答える
listen-address=192.168.50.1
bind-interfaces
no-resolv
no-hosts
pid-file=$WORK_DIR/gate-dns.pid
address=/api.corp/10.99.0.2
CONF
ip netns exec gate dnsmasq -C "$WORK_DIR/gate-dns.conf"

netns_daemon api python3 -m http.server 8080 --bind 10.99.0.20 --directory "$secret/www"
wait_tcp api 10.99.0.20:8080

cat >"$WORK_DIR/order.txt" <<'ORDER'
🚨 緊急
月曜の朝、社員の PC（desk）から、社内の API が使えなくなった。
desk で curl http://api.corp:8080/status を打っても、返事が来ない。

社内ネットワークの正しい姿:
  desk ──（192.168.50.0/24）── gate ──（10.99.0.0/24）── api
  desk  192.168.50.10/24。ゲートウェイと DNS サーバーは gate（192.168.50.1）
  gate  192.168.50.1/24 と 10.99.0.1/24。ルーターと DNS サーバーを兼ねる
  api   10.99.0.20/24。ゲートウェイは gate（10.99.0.1）。8080 番で API を出す
  gate の DNS の設定は、このフォルダの gate-dns.conf

故障は 1 か所とは限らない。下の層から順に切り分けて、すべて直せ。
desk で curl http://api.corp:8080/status の返事が取れればクリア。
ORDER
chown "$LAB_USER:$LAB_USER" "$WORK_DIR/order.txt" "$WORK_DIR/gate-dns.conf"
