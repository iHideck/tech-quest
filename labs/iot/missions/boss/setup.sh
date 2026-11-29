#!/usr/bin/env bash
# 毎回ちがう温室が並んだ農場を動かす。何台かは、夜のうちに電池が切れて落ちている
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/iot/lib/mqtt.sh
source "$LABS_DIR/iot/lib/mqtt.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
# 前の回の農場を止めると、そのデバイスの遺言（offline の保持）が出る。出そろってから消す
pkill -KILL -f "farm\.py run $secret" || true
sleep 0.5
clear_retained lab/iot-boss
python3 "$MISSION_DIR/farm.py" new "$secret"
python3 "$MISSION_DIR/farm.py" start "$secret"
