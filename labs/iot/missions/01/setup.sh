#!/usr/bin/env bash
# 毎回変わる合言葉を、lab/iot-01/orders に保持メッセージで置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/iot/lib/mqtt.sh
source "$LABS_DIR/iot/lib/mqtt.sh"

secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
words=(apple comet maple panda rocket tulip lemon cloud river tiger)
word="${words[RANDOM % ${#words[@]}]}-$((RANDOM % 90 + 10))"
echo "$word" >"$secret/word"

clear_retained lab/iot-01
mosquitto_pub -h "$MQTT_HOST" -t lab/iot-01/orders -r -q 1 -m "$word"
