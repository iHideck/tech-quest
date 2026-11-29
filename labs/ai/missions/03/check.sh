#!/usr/bin/env bash
# model.pkl に、準備のときに残しておいた試験用の画像を読ませる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/test.npz" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
python3 "$MISSION_DIR/grade.py" check "$WORK_DIR" "$secret" "$LAB_USER"
