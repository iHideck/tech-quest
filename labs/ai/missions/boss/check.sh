#!/usr/bin/env bash
# 残しておいた 400 通を filter.py に流し込み、F1 を測る
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/test.csv" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
python3 "$MISSION_DIR/grade.py" check "$WORK_DIR" "$secret" "$LAB_USER"
