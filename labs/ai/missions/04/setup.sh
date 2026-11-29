#!/usr/bin/env bash
# 逆伝播のずれの向きが逆で、隠れ層も 1 つしかない、学べないネットワークを置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
cp "$MISSION_DIR/xor.py" "$MISSION_DIR/config.toml" "$WORK_DIR/"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
