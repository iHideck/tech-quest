#!/usr/bin/env bash
# 迷路のフォルダを作り、どこか深い所に宝を 1 つ隠す。合言葉は毎回変わる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
word="$(openssl rand -hex 4)"
echo "$word" >"$secret/word"

cd "$WORK_DIR"
mkdir -p goal maze/forest/{oak,pine/needles} maze/cave/{dark,wet/drip} maze/river/{left,right}
mkdir -p maze/.hidden/{dust,old-box/inner}
echo "ここは森。宝はなさそうです" >maze/forest/oak/note.txt
echo "宝の地図（やぶれていて読めない）" >maze/cave/dark/treasure-map.txt
echo "からっぽの箱" >maze/river/left/chest.txt
echo "ほこりだらけ" >maze/.hidden/dust/readme.txt
printf '💎 宝を見つけました！\n合言葉: %s\n' "$word" >maze/.hidden/old-box/inner/treasure.txt
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
