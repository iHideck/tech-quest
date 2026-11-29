#!/usr/bin/env bash
# west ─ gw ─ east の 2 つのネットワークを作り、わざと通らないようにしておく（転送が止まり、道も無い）
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/network/lib/netns.sh
source "$LABS_DIR/network/lib/netns.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
west_net="10.$((30 + RANDOM % 5)).$((RANDOM % 256))"
east_net="10.$((35 + RANDOM % 5)).$((RANDOM % 256))"
printf '%s\n' "$west_net.1" >"$secret/gw-west"
printf '%s\n' "$east_net.10" >"$secret/east"

netns_fresh west gw east
veth_link west eth0 gw to-west
veth_link east eth0 gw to-east
ip -n west addr add "$west_net.10/24" dev eth0
ip -n gw addr add "$west_net.1/24" dev to-west
ip -n gw addr add "$east_net.1/24" dev to-east
ip -n east addr add "$east_net.10/24" dev eth0
ip netns exec gw sysctl -qw net.ipv4.ip_forward=0

cat >"$WORK_DIR/order.txt" <<ORDER
🛰️ 指令
west（$west_net.0/24）と east（$east_net.0/24）は、ルーター gw の両側にある。
ところが、west から east の $east_net.10 へ ping が届かない。
gw が 2 つのネットワークの間を中継するように直し、west から east へ ping を通せ。
新しい線は足さないこと（west と east を直接つながない）。
ORDER
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
