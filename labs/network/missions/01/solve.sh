#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
path="$(grep -o '/himitsu/[0-9a-f]*\.html' order.txt)"
sudo tcpdump -i eth0 -w capture.pcap 'tcp port 80' &
sleep 1
curl -s "http://web$path" >/dev/null
sleep 1
kill %1
wait
