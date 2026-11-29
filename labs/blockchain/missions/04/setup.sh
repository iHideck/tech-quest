#!/usr/bin/env bash
# 難しさ 6 で掘ってある chain.json を置き、合言葉を決める。
# chain.json は、掘るのに 30 秒ほどかかるので、前もって minichain で作ってある。ブロックの形を変えたら、
# new chain.json --difficulty 6 と add "alice -> bob 5"・add "bob -> carol 3" で作り直す
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
word="$(openssl rand -hex 4)"
echo "$word" >"$secret/word"

cp "$MISSION_DIR/chain.json" "$WORK_DIR/chain.json"
echo "$word" >"$WORK_DIR/passphrase.txt"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
