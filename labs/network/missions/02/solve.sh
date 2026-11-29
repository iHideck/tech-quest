#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
subnet=$(grep -oE '10\.[0-9.]+/[0-9]+' order.txt)
ipcalc -nb "$subnet"
first=$(ipcalc -nb "$subnet" | awk '/HostMin/ {print $2}')
last=$(ipcalc -nb "$subnet" | awk '/HostMax/ {print $2}')
prefix=${subnet#*/}
echo "red: $first/$prefix  blue: $last/$prefix"
sudo ip netns add red
sudo ip netns add blue
sudo ip -n red link add eth0 type veth peer name eth0 netns blue
sudo ip -n red addr add "$first/$prefix" dev eth0
sudo ip -n blue addr add "$last/$prefix" dev eth0
sudo ip -n red link set eth0 up
sudo ip -n blue link set eth0 up
sudo ip netns exec red ping -c 3 "$last"
