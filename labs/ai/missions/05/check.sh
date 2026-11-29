#!/usr/bin/env bash
# 毎回ちがう点数の並びで、softmax と sample_top_k を数で確かめる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
[ -f "$WORK_DIR/sampling.py" ] || fail "sampling.py がありません。lab reset $MISSION_ID で作り直せます"
python3 "$MISSION_DIR/grade.py" "$WORK_DIR" "$LAB_USER"
