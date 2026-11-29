#!/usr/bin/env bash
# 毎回ちがうしきい値を config.json に置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/iot/lib/mqtt.sh
source "$LABS_DIR/iot/lib/mqtt.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
threshold="$((RANDOM % 12 + 30)).$((RANDOM % 2 * 5))"
echo "$threshold" >"$secret/threshold"
clear_retained lab/iot-04

printf '{"threshold": %s}\n' "$threshold" >"$WORK_DIR/config.json"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
