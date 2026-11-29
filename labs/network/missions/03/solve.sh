#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
sudo ip -n gw -4 -br addr
gw_west=$(sudo ip -n gw -4 -br addr show dev to-west | awk '{print $3}')
gw_east=$(sudo ip -n gw -4 -br addr show dev to-east | awk '{print $3}')
echo "gw の west 側: ${gw_west%/*}  east 側: ${gw_east%/*}"
sudo ip netns exec gw sysctl -w net.ipv4.ip_forward=1
sudo ip -n west route add default via "${gw_west%/*}"
sudo ip -n east route add default via "${gw_east%/*}"
east=$(sudo ip -n east -4 -br addr show dev eth0 | awk '{print $3}')
sudo ip netns exec west ping -c 3 "${east%/*}"
sudo ip netns exec west traceroute -n "${east%/*}"
