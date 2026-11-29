#!/usr/bin/env bash
# 札の付け間違いが混じった訓練データと、まだ 1 個しか見ない下書きの fruit.py を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
cp "$MISSION_DIR/train.csv" "$MISSION_DIR/sample.csv" "$MISSION_DIR/fruit.py" "$WORK_DIR/"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
