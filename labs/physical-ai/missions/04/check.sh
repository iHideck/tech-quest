#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
seeds="/var/lib/lab/$MISSION_ID/seeds"
[ -f "$seeds" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
planner="$WORK_DIR/astar.py"
[ -f "$planner" ] || fail "astar.py がありません。lab reset $MISSION_ID で、ひな形を置き直せます"
python="$(command -v python3)"
if as_learner "$python" "$LABS_DIR/physical-ai/planner.py" "$planner" --grade "$(cat "$seeds")"; then
  ok "どの倉庫でも、壁を通らない最短の道を、少ない手間で見つけました"
else
  fail "まだ A* になっていません。❌ の行を見て、heuristic と優先度を直しましょう"
fi
