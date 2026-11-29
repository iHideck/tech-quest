#!/usr/bin/env bash
# backup.sh を学ぶ人として何度か動かし、決まりどおりに動くかを確かめる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/word"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
cd "$WORK_DIR"
[ -f backup.sh ] || fail "backup.sh がありません。lab reset $MISSION_ID で、ひな形を置き直せます"
[ -x backup.sh ] || fail "backup.sh を動かせません。chmod +x backup.sh で、実行の権限を足しましょう"
head -1 backup.sh | grep -q '^#!' || fail "backup.sh の 1 行目に、シバン（#!/bin/bash）を書きましょう"

trial="$(mktemp -d /tmp/lab-linux-05.XXXXXX)"
trap 'rm -rf "$trial"' EXIT
chown "$LAB_USER:$LAB_USER" "$trial"

# backup.sh を、学ぶ人として作業場所で動かす。出力は $output、終了コードは $code に入れる
run() {
  if output="$(as_learner timeout 20 ./backup.sh "$@" 2>&1 </dev/null)"; then code=0; else code=$?; fi
  [ "$code" -ne 124 ] || fail "backup.sh が 20 秒で終わりませんでした。入力を待っていませんか"
}
archives() {
  [ -d "$1" ] || return 0
  find "$1" -maxdepth 1 -type f -name '*.tar.gz' -printf '%f\n' | sort
}

run "$trial/nothing" "$trial/out0"
[ "$code" -ne 0 ] || fail "無いフォルダを渡したのに、終了コードが 0（うまくいった）でした。exit 1 で終わりましょう"
[ "$code" -eq 1 ] || fail "無いフォルダを渡したときの終了コードが $code でした。exit 1 で終わりましょう"
[ -n "$output" ] || fail "無いフォルダを渡したときに、何も表示されませんでした。何がいけないかを echo で伝えましょう"
[ -z "$(archives "$trial/out0")" ] || fail "無いフォルダを渡したのに、置き場に tar.gz ができています"
ok "フォルダが無いときは、説明を出して 1 で終わります"

run data "$trial/out"
[ "$code" -eq 0 ] || fail "./backup.sh data <置き場> の終了コードが $code でした: $(tail -n 1 <<<"$output")"
first="$(archives "$trial/out")"
[ -n "$first" ] || fail "置き場（2 つ目の引数）に tar.gz ができていません"
[ "$(wc -l <<<"$first")" -eq 1 ] || fail "1 回動かしただけで、置き場に tar.gz が 2 つ以上できました"
grep -Eq '^data-[0-9]{8}-[0-9]{6}\.tar\.gz$' <<<"$first" ||
  fail "できたファイルの名前が $first です。data-$(date +%Y%m%d-%H%M%S).tar.gz のように、<名前>-<日時>.tar.gz にしましょう"
mkdir "$trial/x"
tar -xzf "$trial/out/$first" -C "$trial/x" 2>/dev/null || fail "$first を tar -xzf で取り出せません。tar -czf でまとめましょう"
while read -r file; do
  copy="$(find "$trial/x" -type f -name "$(basename "$file")" | head -n 1)"
  if [ -z "$copy" ] || ! cmp -s "data/$file" "$copy"; then
    fail "$first の中に、data/$file と同じ中身のファイルがありません"
  fi
done < <(cd data && find . -type f | sed 's|^\./||')
ok "data を $first にまとめました"

newest="$first"
for _ in 1 2 3; do
  sleep 1.1
  run data "$trial/out"
  [ "$code" -eq 0 ] || fail "2 回目からの ./backup.sh の終了コードが $code でした: $(tail -n 1 <<<"$output")"
  newest="$(archives "$trial/out" | tail -n 1)"
done
count="$(archives "$trial/out" | wc -l)"
[ "$count" -le 3 ] || fail "4 回動かしたら、置き場に $count 個残りました。新しい 3 つだけを残しましょう"
[ "$count" -eq 3 ] || fail "4 回動かしたら、置き場に $count 個しか残りませんでした。日時に秒まで入れて、古いものだけを消しましょう"
if archives "$trial/out" | grep -qx "$first"; then
  fail "4 回動かしたら、いちばん古い $first が残っていました。消すのは古いほうです"
fi
archives "$trial/out" | grep -qx "$newest" || fail "4 回動かしたら、いちばん新しいものが消えていました。消すのは古いほうです"
ok "4 回動かして、新しい 3 つだけが残りました"

mkdir "$trial/photos"
echo "ねこの写真 $(cat "$secret")" >"$trial/photos/cat.txt"
chown -R "$LAB_USER:$LAB_USER" "$trial/photos"
run "$trial/photos" "$trial/out2"
[ "$code" -eq 0 ] || fail "ほかのフォルダ（$trial/photos）を渡したときの終了コードが $code でした: $(tail -n 1 <<<"$output")"
archives "$trial/out2" | grep -Eq '^photos-[0-9]{8}-[0-9]{6}\.tar\.gz$' ||
  fail "$trial/photos を渡したら、photos-<日時>.tar.gz ができませんでした。フォルダの名前は basename で取り出しましょう"
ok "ほかのフォルダも、名前どおりにまとめられます"
