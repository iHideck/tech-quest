#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
sudo ip netns exec house tcpdump -i eth0 -n -c 4 tcp
port=$(sudo ip netns exec house tshark -i eth0 -c 1 -f 'tcp[tcpflags] == tcp-syn' -T fields -e tcp.dstport 2>/dev/null)
echo "$port"
sudo ip netns exec house nc -l "$port" | tee received.txt
