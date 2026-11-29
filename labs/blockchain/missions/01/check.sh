#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/answer"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
answer_file="$WORK_DIR/answer.txt"
[ -f "$answer_file" ] || fail "answer.txt がありません。書きかえられたファイルの名前を書きます（例: echo files/receipt-01.txt > answer.txt）"

names="$(grep -o 'receipt-[0-9]*\.txt' "$answer_file" | sort -u || true)"
[ -n "$names" ] || fail "answer.txt に、receipt-00.txt の形の名前が見つかりません"
[ "$(wc -l <<<"$names")" -eq 1 ] || fail "answer.txt には、名前を 1 つだけ書きます"
expected="$(cat "$secret")"
[ "$names" = "$expected" ] || fail "$names は書きかえられていません。sha256sum -c SHA256SUMS で、FAILED と出るファイルを探しましょう"
ok "書きかえられたファイル $expected を見つけました"
