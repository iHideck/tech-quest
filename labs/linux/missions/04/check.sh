#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
jobs="/var/lib/lab/$MISSION_ID/jobs"
[ -f "$jobs" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"

# 同じ PID が別のプロセスに使い回されていても見分けられるよう、名前も合わせて見る
alive() {
  [ "$(ps -o comm= -p "$2" 2>/dev/null)" = "$1" ] && [ "$(ps -o stat= -p "$2" | cut -c1)" != Z ]
}

while read -r name pid role; do
  [ "$role" = worker ] || continue
  alive "$name" "$pid" || fail "終わらせてはいけない仕事 $name（PID $pid）が終わっています。lab reset $MISSION_ID でやり直してください"
done <"$jobs"
read -r name pid _ < <(grep ' runaway$' "$jobs") || fail "準備の記録が足りません。lab reset $MISSION_ID でやり直してください"
if alive "$name" "$pid"; then
  [ "$(ps -o stat= -p "$pid" | cut -c1)" != T ] || fail "$name（PID $pid）は、一時停止しているだけです。kill で終わらせましょう"
  fail "まだ CPU を食い続けているプロセスがあります。ps の %CPU で探しましょう"
fi
[ ! -e "$WORK_DIR/.tired" ] || fail "暴走は 30 分たって、ひとりでに止まりました。lab reset $MISSION_ID でやり直してください"
ok "暴走していた $name（PID $pid）を終わらせました"
ok "ほかの 4 つの仕事は、動き続けています"
