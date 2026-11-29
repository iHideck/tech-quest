#!/usr/bin/env bash
# 採点に使う迷路の種を毎回 8 つ選び、ロボットの頭脳のひな形を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
shuf -i 1000-99999 -n 8 | paste -sd, - >"$secret/seeds"

cat >"$WORK_DIR/brain.py" <<'PY'
def decide(sensors):
    # sensors["front"]・sensors["left"]・sensors["right"] は、壁までの空きマスの数
    # "forward"・"left"・"right"・"back" のどれかを返す
    return "forward"
PY
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
