#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
chmod 600 diary.txt
sudo chgrp club club
chmod 770 club
chmod 755 lock.sh
sudo chown "$LAB_USER:$LAB_USER" letter.txt
chmod 600 letter.txt
