#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/layout.json" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
python3 "$MISSION_DIR/judge.py" "$secret/layout.json" "$secret/answer" \
  "$WORK_DIR/filter.txt" "$WORK_DIR/hottest.txt"
