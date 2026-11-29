#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/word"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
word="$(cat "$secret")"
cd "$WORK_DIR"

# 今の権限を「rw-rw-rw-（666）」の形で見せる
mode_of() { stat -c '%A（%a）' "$1" | cut -c2-; }

must_keep() {
  [ -e "$1" ] || fail "$1 がありません。lab reset $MISSION_ID でやり直してください"
  grep -q "$2" "$1" || fail "$1 の中身が変わっています。権限だけを直します。lab reset $MISSION_ID でやり直してください"
}

must_keep diary.txt "$word"
must_keep club/schedule.txt "そうじ当番"
must_keep lock.sh "日記に鍵をかけました"
must_keep letter.txt "$word"

[ "$(stat -c %U diary.txt)" = "$LAB_USER" ] || fail "diary.txt の持ち主が $(stat -c %U diary.txt) です。$LAB_USER に戻しましょう"
[ "$(stat -c %a diary.txt)" = 600 ] || fail "diary.txt の権限が $(mode_of diary.txt)です。自分だけが読み書きできる形にしましょう"
ok "日記は、自分だけが読み書きできます"

[ "$(stat -c %G club)" = club ] || fail "club フォルダのグループが $(stat -c %G club) です。グループを club にしましょう（club に入っていないので、sudo が要ります）"
[ "$(stat -c %U club)" = "$LAB_USER" ] || fail "club フォルダの持ち主は $LAB_USER のままにしましょう"
[ "$(stat -c %a club)" = 770 ] || fail "club フォルダの権限が $(mode_of club)です。自分と club の仲間は中を見てファイルを作れて、ほかの人は中を見ることも入ることもできない形にしましょう"
ok "club フォルダを、仲間だけで使えるようにしました"

[ "$(stat -c %U lock.sh)" = "$LAB_USER" ] || fail "lock.sh の持ち主が $(stat -c %U lock.sh) です。$LAB_USER に戻しましょう"
[ "$(stat -c %a lock.sh)" = 755 ] || fail "lock.sh の権限が $(mode_of lock.sh)です。だれでも読んで動かせて、書きかえられるのは自分だけの形にしましょう"
ok "lock.sh を、だれでも動かせるようにしました"

[ "$(stat -c %U letter.txt)" = "$LAB_USER" ] || fail "letter.txt の持ち主が $(stat -c %U letter.txt) です。持ち主を $LAB_USER にしましょう（sudo が要ります）"
[ "$(stat -c %a letter.txt)" = 600 ] || fail "letter.txt の権限が $(mode_of letter.txt)です。自分だけが読み書きできる形にしましょう"
ok "手紙を取り返しました"
