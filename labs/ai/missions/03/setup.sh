#!/usr/bin/env bash
# digits を、学ぶ人に渡す分と試験に残す分に分け、決定木の下書きの train.py を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
python3 "$MISSION_DIR/grade.py" make "$WORK_DIR" "$secret"
cp "$MISSION_DIR/train.py" "$WORK_DIR/"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
