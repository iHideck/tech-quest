#!/usr/bin/env bash
# 荷物の重さが毎回変わるドローンを用意し、ゲインのひな形を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
python3 -c 'import random; print(f"{random.uniform(1.2, 1.6):.2f}")' >"$secret/mass"
cat >"$WORK_DIR/drone.toml" <<TOML
# 荷物を積んだドローン
mass = $(cat "$secret/mass")  # 重さ [kg]
target = 2.0  # 浮かべる高さ [m]
TOML

cat >"$WORK_DIR/gains.toml" <<'TOML'
# PID のゲイン。書きかえたら lab check physical-ai-03 で採点する
kp = 0.0
ki = 0.0
kd = 0.0
TOML
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
