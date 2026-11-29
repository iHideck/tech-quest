#!/usr/bin/env bash
# 毎回ちがう配置の夜の工場（lab/iot-02/night）を動かす。前の回の工場は止める
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/iot/lib/mqtt.sh
source "$LABS_DIR/iot/lib/mqtt.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
pkill -f "iot/factory\.py $secret/layout\.json" || true
clear_retained lab/iot-02

python3 "$MISSION_DIR/layout.py" "$secret/layout.json" "$secret/answer"
setsid nohup python3 "$LABS_DIR/iot/factory.py" "$secret/layout.json" \
  >"$secret/factory.log" 2>&1 </dev/null &
