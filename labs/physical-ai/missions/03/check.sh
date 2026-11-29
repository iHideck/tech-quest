#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
mass="/var/lib/lab/$MISSION_ID/mass"
[ -f "$mass" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
gains="$WORK_DIR/gains.toml"
[ -f "$gains" ] || fail "gains.toml がありません。lab reset $MISSION_ID で、ひな形を置き直せます"
python="$(command -v python3)"
if as_learner "$python" "$LABS_DIR/physical-ai/drone.py" --gains "$gains" \
  --mass "$(cat "$mass")" --target 2.0 --grade; then
  ok "重いドローンが、行き過ぎず、速く、ぴたりと 2 m に浮かびました"
else
  fail "満たしていない目標があります。drone.py --drone drone.toml でグラフを見ながら、ゲインを直しましょう"
fi
