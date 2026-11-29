#!/usr/bin/env bash
# 農場をはじめの様子に戻してから watcher.py を動かし、出来事を起こしてまとめを確かめる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/iot/lib/mqtt.sh
source "$LABS_DIR/iot/lib/mqtt.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/initial.json" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
[ -f "$WORK_DIR/watcher.py" ] || fail "watcher.py がありません。~/missions/iot-boss に作ってください"
refuse_if_running watcher.py

python3 "$MISSION_DIR/farm.py" start "$secret"
clear_retained lab/iot-boss/summary
cleanup() {
  stop_learner
  rm -f "${LEARNER_LOG:-}"
}
trap cleanup EXIT
start_learner python3 watcher.py
python3 "$MISSION_DIR/judge.py" "$secret" "$LEARNER_PID" "$LEARNER_LOG"
