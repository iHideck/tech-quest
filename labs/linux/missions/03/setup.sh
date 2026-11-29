#!/usr/bin/env bash
# 4 つのものの権限を、毎回ちがう形で崩しておく。日記と手紙の合言葉も毎回変わる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
word="$(openssl rand -hex 4)"
echo "$word" >"$secret/word"

getent group club >/dev/null || groupadd club
id sora >/dev/null 2>&1 || useradd -M -s /usr/sbin/nologin -G club sora

cd "$WORK_DIR"
cat >orders.txt <<'EOF'
指示書: 部屋の権限を、次のとおりに直すこと

diary.txt   自分だけが読み書きできる。ほかはだれも読めない
club/       グループを club にする。自分と club の仲間は、中を見てファイルを作れる。ほかの人は、中を見ることも入ることもできない
lock.sh     だれでも読んで動かせる。書きかえられるのは自分だけ
letter.txt  持ち主を自分（learner）にする。自分だけが読み書きできる

できたら lab check linux-03
EOF
printf '今日の日記\nだれにも言えない合言葉: %s\n' "$word" >diary.txt
mkdir club
echo "部室のそうじ当番: sora" >club/schedule.txt
cat >lock.sh <<'EOF'
#!/bin/bash
echo "🔒 日記に鍵をかけました"
EOF
printf 'learner さんへ\n合言葉は %s です\n' "$word" >letter.txt
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"

chmod "$(shuf -n 1 -e 666 664 644)" diary.txt
chmod "$(shuf -n 1 -e 777 775 755)" club
chmod "$(shuf -n 1 -e 644 664 600)" lock.sh
chown root:root letter.txt
chmod "$(shuf -n 1 -e 600 640)" letter.txt
