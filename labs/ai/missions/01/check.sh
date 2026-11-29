#!/usr/bin/env bash
# 毎回ちがう 2000 個の果物を作り、fruit.py の predict に当てさせる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
[ -f "$WORK_DIR/fruit.py" ] || fail "fruit.py がありません。lab reset $MISSION_ID で作り直せます"
python3 "$MISSION_DIR/grade.py" "$WORK_DIR" "$LAB_USER"
