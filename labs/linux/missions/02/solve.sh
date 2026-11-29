#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
grep ' 404 ' access.log | cut -d' ' -f1 | sort | uniq -c | sort -rn | head -1 | awk '{print $2}' >answer.txt
ip=$(cat answer.txt)
grep "^$ip " access.log | grep ' 404 ' >evidence.txt
