#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/answer"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
answer_file="$WORK_DIR/answer.txt"
[ -f "$answer_file" ] || fail "answer.txt がありません。書きかえられたブロックの番号を書きます（例: echo 12 > answer.txt）"

answer="$(grep -o '[0-9]\+' "$answer_file" | head -n 1 || true)"
[ -n "$answer" ] || fail "answer.txt に、ブロックの番号が見つかりません"
expected="$(cat "$secret")"
if [ "$answer" -eq $((expected + 1)) ]; then
  fail "#$answer は、前のハッシュが合わないと分かったブロックです。#$answer の中身は書きかわっていません。書きかえられたのは、どのブロックでしょう"
fi
[ "$answer" -eq "$expected" ] || fail "#$answer は書きかえられていません。python3 -m minichain verify ledger.json で、最初に ❌ が出るところを見ましょう"
ok "書きかえられたブロック #$expected を見破りました"
