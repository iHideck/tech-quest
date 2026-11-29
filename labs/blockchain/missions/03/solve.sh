#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

export PYTHONPATH="$LABS_DIR/blockchain"
cd "$WORK_DIR"
python3 -m minichain verify ledger.json >report.txt || true
awk '/❌/ { sub("#", "", $1); print $1 - 1; exit }' report.txt >answer.txt
