#!/usr/bin/env bash
# まとめる data フォルダ（中身の合言葉は毎回変わる）と、決まりだけを書いた backup.sh を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
word="$(openssl rand -hex 4)"
echo "$word" >"$secret/word"

cd "$WORK_DIR"
mkdir -p data/memo
printf 'だいじなメモ\n合言葉: %s\n' "$word" >data/notes.txt
printf '牛乳を買う\n本を返す\n' >data/todo.txt
printf '来週の予定: %s\n' "$word" >data/memo/plan.txt
cat >backup.sh <<EOF
#!/bin/bash
# バックアップ係。使い方: ./backup.sh <まとめるフォルダ> <置き場>
#
# 決まり
#   1. まとめるフォルダが無ければ、説明を出して、終了コード 1 で終わる（置き場には何も作らない）
#   2. 置き場（無ければ作る）に、<フォルダの名前>-<日時>.tar.gz を作る
#      日時は date +%Y%m%d-%H%M%S の形（例: data-$(date +%Y%m%d-%H%M%S).tar.gz）
#   3. 置き場には、そのフォルダのまとめを、新しいものから 3 つだけ残す
#
# この下に書き足し、chmod +x backup.sh で動かせるようにしましょう
EOF
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
