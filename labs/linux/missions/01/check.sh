#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/word"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
treasure="$WORK_DIR/goal/treasure.txt"
[ -f "$treasure" ] || fail "goal に treasure.txt がありません"
grep -q "合言葉: $(cat "$secret")" "$treasure" || fail "goal の treasure.txt は、迷路に隠れていた本物と中身がちがいます"
if [ -n "$(find "$WORK_DIR/maze" -name treasure.txt)" ]; then
  fail "迷路にまだ treasure.txt が残っています。写す（cp）のではなく、動かして（mv）ください"
fi
ok "宝を goal に運びました"
