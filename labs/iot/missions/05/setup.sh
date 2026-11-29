#!/usr/bin/env bash
# 毎回ちがうパスワードを accounts.txt に置く。前の回のブローカー（1885 番）は止める
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

fuser -k -n tcp 1885 >/dev/null 2>&1 || true
reset_workdir
secret="/var/lib/lab/$MISSION_ID"
install -d -m 700 "$secret"
openssl rand -hex 6 >"$secret/sensor"
openssl rand -hex 6 >"$secret/viewer"

printf 'sensor %s\nviewer %s\n' "$(cat "$secret/sensor")" "$(cat "$secret/viewer")" \
  >"$WORK_DIR/accounts.txt"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"
chmod 600 "$WORK_DIR/accounts.txt"
