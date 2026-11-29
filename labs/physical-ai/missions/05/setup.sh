#!/usr/bin/env bash
# 採点に使う、穴と崖のある倉庫の種を毎回 3 つ選び、穴の罰が抜けた報酬を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
shuf -i 1000-99999 -n 3 | paste -sd, - >"$secret/seeds"

cat >"$WORK_DIR/reward.py" <<'PY'
def reward(event):
    # event は "move"（進んだ）・"wall"（壁に当たった）・"hole"（穴に落ちた）・"goal"（着いた）
    if event == "goal":
        return 10
    return -1
PY
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
