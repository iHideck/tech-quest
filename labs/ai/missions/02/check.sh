#!/usr/bin/env bash
# config.toml の学習率と回数で、準備のときに残した記録を学習し直して、誤差を確かめる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/data.csv" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
[ -f "$WORK_DIR/config.toml" ] || fail "config.toml がありません。lab reset $MISSION_ID で作り直せます"
python3 "$MISSION_DIR/grade.py" check "$WORK_DIR" "$secret"
