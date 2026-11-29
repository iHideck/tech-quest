#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
seeds="/var/lib/lab/$MISSION_ID/seeds"
[ -f "$seeds" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
brain="$WORK_DIR/brain.py"
[ -f "$brain" ] || fail "brain.py がありません。lab reset $MISSION_ID で、ひな形を置き直せます"
python="$(command -v python3)"
if as_learner "$python" "$LABS_DIR/physical-ai/maze.py" "$brain" --grade "$(cat "$seeds")"; then
  ok "毎回ちがう 8 つの迷路で、電池が切れる前に出口に着きました"
else
  fail "出口に着けない迷路があります。❌ の行の --seed を付けて maze.py を動かし、ようすを見て直しましょう"
fi
