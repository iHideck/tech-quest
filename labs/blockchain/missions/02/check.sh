#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/answer"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
answer_file="$WORK_DIR/answer.txt"
[ -f "$answer_file" ] || fail "answer.txt がありません。本物の注文書の名前を、1 行に 1 つずつ書きます"

got="$(grep -o 'order-[0-9]\+' "$answer_file" | sort -u || true)"
[ -n "$got" ] || fail "answer.txt に、order-1.txt のような名前が見つかりません"
want="$(sort -u "$secret")"
for name in $got; do
  grep -qx "$name" <<<"$want" || fail "$name.txt は本物ではありません。お店の公開鍵で確かめましたか"
done
for name in $want; do
  grep -qx "$name" <<<"$got" || fail "本物なのに answer.txt に書かれていない注文書があります"
done
ok "本物の注文書 $(wc -l <<<"$want") 通を、すべて見抜きました"
