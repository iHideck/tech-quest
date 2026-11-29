#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID"
[ -f "$secret/seeds" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
filter="$WORK_DIR/filter.py"
[ -f "$filter" ] || fail "filter.py がありません。lab reset $MISSION_ID で、ひな形を置き直せます"
python="$(command -v python3)"
if as_learner "$python" "$LABS_DIR/physical-ai/rangefinder.py" run "$filter" \
  --grade "$(cat "$secret/seeds")" --bias "$(cat "$secret/bias")"; then
  ok "かたよりを校正で消し、ノイズをフィルターで減らせました"
else
  fail "誤差がまだ大きいです。かたよりを引いているか、カルマンフィルターを使っているかを見直しましょう"
fi
