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
  alive "$name" "$pid" || fail "止めてはいけない仕事 $name（PID $pid）が止まっています。lab reset $MISSION_ID でやり直してください"
done <"$jobs"
read -r name pid _ < <(grep ' runaway$' "$jobs")
if alive "$name" "$pid"; then
  fail "まだ CPU を食い続けているプロセスがあります。ps の %CPU で探しましょう"
fi
[ ! -e "$WORK_DIR/.tired" ] || fail "暴走は 30 分たって、ひとりでに止まりました。lab reset $MISSION_ID でやり直してください"
ok "暴走していた $name（PID $pid）を止めました"
ok "ほかの 4 つの仕事は、動き続けています"
