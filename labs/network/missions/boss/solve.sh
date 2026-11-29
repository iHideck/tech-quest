#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
sudo ip -n desk addr del 192.168.50.10/29 dev eth0
sudo ip -n desk addr add 192.168.50.10/24 dev eth0
sudo ip -n desk route add default via 192.168.50.1
sudo ip netns exec desk ping -c 1 192.168.50.1
sudo ip -n api route add default via 10.99.0.1
sudo ip netns exec desk ping -c 1 10.99.0.20
sudo ip netns exec gate iptables -D FORWARD 1
sudo ip netns exec desk nc -z -v -w 3 10.99.0.20 8080
sed -i 's|^address=/api.corp/.*|address=/api.corp/10.99.0.20|' gate-dns.conf
sudo kill "$(cat gate-dns.pid)"
sleep 1
sudo ip netns exec gate dnsmasq -C gate-dns.conf
sudo ip netns exec desk curl -s http://api.corp:8080/status
