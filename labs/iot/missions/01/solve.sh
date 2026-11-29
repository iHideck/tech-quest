#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

word="$(mosquitto_sub -h mqtt -t lab/iot-01/orders -C 1 -W 5)"
mosquitto_pub -h mqtt -t lab/iot-01/reply -r -m "$word"
