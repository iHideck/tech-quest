#!/usr/bin/env bash
# 作り物のメッセージを毎回作り直し、学習用と試しに読む分を置き、試験用の 400 通を残す
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
python3 "$MISSION_DIR/grade.py" make "$WORK_DIR" "$secret"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
