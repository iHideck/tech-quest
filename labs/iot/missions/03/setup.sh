#!/usr/bin/env bash
# 毎回ちがう名前のデバイスと、穴あきの device.py を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/iot/lib/mqtt.sh
source "$LABS_DIR/iot/lib/mqtt.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
id="greenhouse-$(openssl rand -hex 2)"
echo "$id" >"$secret/device-id"
clear_retained lab/iot-03

echo "$id" >"$WORK_DIR/device-id.txt"
cp "$MISSION_DIR/device.py" "$WORK_DIR/device.py"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
