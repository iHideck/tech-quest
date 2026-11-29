#!/usr/bin/env bash
# guard.py を動かし、試しの値を流して、知らせを確かめる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/iot/lib/mqtt.sh
source "$LABS_DIR/iot/lib/mqtt.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/threshold"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
[ -f "$WORK_DIR/guard.py" ] || fail "guard.py がありません。~/missions/iot-04 に作ってください"
refuse_if_running guard.py
clear_retained lab/iot-04

cleanup() {
  stop_learner
  rm -f "${LEARNER_LOG:-}"
}
trap cleanup EXIT
start_learner python3 guard.py
python3 "$MISSION_DIR/judge.py" "$(cat "$secret")" "$LEARNER_PID" "$LEARNER_LOG"
