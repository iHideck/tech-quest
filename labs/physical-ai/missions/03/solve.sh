#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cat >"$WORK_DIR/gains.toml" <<'TOML'
kp = 40.0
ki = 12.0
kd = 14.0
TOML
