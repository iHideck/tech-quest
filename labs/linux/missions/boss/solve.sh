#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
rm logs/debug.log
sudo chown "$LAB_USER:$LAB_USER" shop.conf
read -r keeper < <(ps -o pid= -C old-shop-keeper)
read -r old < <(ps -o pid= --ppid "$keeper")
sudo kill "$keeper"
sudo kill "$old"
sleep 1
./start.sh
