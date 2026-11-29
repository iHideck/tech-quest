#!/usr/bin/env bash
# 毎回ちがうアクセスログを作る。404 をいちばん多く出した IP（犯人）と、その 404 の行を答えとして残す
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
log="$WORK_DIR/access.log"
python3 "$LABS_DIR/linux/data/accesslog.py" mission "$log" "$secret"

# 生成器を直したときに、犯人が 1 人に決まらないログを出さないよう、作ったログで数え直す
counts="$(awk '$9 == 404 {print $1}' "$log" | sort | uniq -c | sort -rn | head -2)"
top_ip="$(awk 'NR == 1 {print $2}' <<<"$counts")"
top_n="$(awk 'NR == 1 {print $1}' <<<"$counts")"
next_n="$(awk 'NR == 2 {print $1}' <<<"$counts")"
if [ "$top_ip" != "$(cat "$secret/culprit")" ] || [ "$top_n" -le "$next_n" ]; then
  echo "犯人が 1 人に決まるログを作れませんでした" >&2
  exit 1
fi
awk -v ip="$top_ip" '$1 == ip && $9 == 404' "$log" >"$secret/evidence"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
