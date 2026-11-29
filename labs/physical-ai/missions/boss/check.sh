#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/seeds" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
robot="$WORK_DIR/robot.py"
[ -f "$robot" ] || fail "robot.py がありません。lab reset $MISSION_ID で、前の担当者のものを置き直せます"
python="$(command -v python3)"
if as_learner "$python" "$LABS_DIR/physical-ai/warehouse.py" "$robot" \
  --grade "$(cat "$secret/seeds")" --bias "$(cat "$secret/bias")"; then
  ok "センサー・経路計画・PID がそろい、倉庫ロボットが荷物を運び切りました"
else
  fail "まだ運び切れない倉庫があります。💥 の行の最後に書いたレッスンの部品を見直しましょう"
fi
