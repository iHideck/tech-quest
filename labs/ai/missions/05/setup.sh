#!/usr/bin/env bash
# 中身の無い sampling.py と、それを使って文を作る generate.py を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
cp "$MISSION_DIR/sampling.py" "$MISSION_DIR/generate.py" "$WORK_DIR/"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
