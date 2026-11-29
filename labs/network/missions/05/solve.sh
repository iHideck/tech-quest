#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
sudo ip netns exec guest curl -s http://shop.lab/
sudo ip -n town -4 -br addr show dev eth0
cat dnsmasq.conf
new=$(sudo ip -n town -4 -o addr show dev eth0 | awk '{print $4}' | cut -d/ -f1 | grep -vE '\.(53|80)$')
sudo ip netns exec guest curl -s "http://$new/"
sed -i "s|^address=/shop.lab/.*|address=/shop.lab/$new|" dnsmasq.conf
sudo kill "$(cat dnsmasq.pid)"
sleep 1
sudo ip netns exec town dnsmasq -C dnsmasq.conf
sudo ip netns exec guest dig +short shop.lab
sudo ip netns exec guest curl -s http://shop.lab/
