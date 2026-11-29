#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
seeds="/var/lib/lab/$MISSION_ID/seeds"
[ -f "$seeds" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
reward="$WORK_DIR/reward.py"
[ -f "$reward" ] || fail "reward.py がありません。lab reset $MISSION_ID で、ひな形を置き直せます"
python="$(command -v python3)"
if as_learner "$python" "$LABS_DIR/physical-ai/gridworld.py" "$reward" --grade "$(cat "$seeds")"; then
  ok "穴を避けて、ゴールへ着く動き方を学ばせました"
else
  fail "成功率が 90% に届かない倉庫があります。--world holes --seed で、学んだ矢印を見て直しましょう"
fi
