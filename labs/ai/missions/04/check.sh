#!/usr/bin/env bash
# 学ぶ人の train を、毎回ちがう乱数の種で 5 回学習させ、XOR を全問正解できるかを見る
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
[ -f "$WORK_DIR/xor.py" ] || fail "xor.py がありません。lab reset $MISSION_ID で作り直せます"
[ -f "$WORK_DIR/config.toml" ] || fail "config.toml がありません。lab reset $MISSION_ID で作り直せます"
python3 "$MISSION_DIR/grade.py" "$WORK_DIR" "$LAB_USER"
