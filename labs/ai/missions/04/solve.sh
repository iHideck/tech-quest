#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
sed -i 's/d_out = (y - out)/d_out = (out - y)/' xor.py
sed -i 's/^hidden = .*/hidden = 8/' config.toml
python3 xor.py
