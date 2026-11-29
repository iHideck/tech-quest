#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

sleep 2
pid=$(ps -u "$LAB_USER" -o pid= --sort=-%cpu | head -1)
kill "$pid"
sleep 2
kill -KILL "$pid"
sleep 1
