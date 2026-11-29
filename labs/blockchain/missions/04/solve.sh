#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

export PYTHONPATH="$LABS_DIR/blockchain"
cd "$WORK_DIR"
python3 -m minichain add chain.json "合言葉 $(cat passphrase.txt)"
