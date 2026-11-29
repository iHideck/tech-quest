#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
sha256sum --quiet -c SHA256SUMS >failed.txt || true
cut -d: -f1 failed.txt >answer.txt
