#!/usr/bin/env bash
# 大きさの幅が毎回ちがう転送の記録と、学習率が小さすぎる設定を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
python3 "$MISSION_DIR/grade.py" make "$WORK_DIR" "$secret"
cp "$secret/data.csv" "$MISSION_DIR/train.py" "$MISSION_DIR/config.toml" "$WORK_DIR/"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
