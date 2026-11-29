#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
echo 'lab/iot-02/night/line2/+/temperature' >filter.txt
mosquitto_sub -h mqtt -t "$(cat filter.txt)" -v -C 12 -W 10 | sort -k 2 -n | tail -n 1 | cut -d / -f 5 >hottest.txt
