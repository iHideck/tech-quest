#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
mosquitto_passwd -c -b passwd sensor "$(grep '^sensor ' accounts.txt | cut -d ' ' -f 2)"
mosquitto_passwd -b passwd viewer "$(grep '^viewer ' accounts.txt | cut -d ' ' -f 2)"
cat >acl <<'EOF'
user sensor
topic write sensors/#

user viewer
topic read sensors/#
EOF
chmod 600 acl
cat >mosquitto.conf <<'EOF'
listener 1885
allow_anonymous false
password_file /home/learner/missions/iot-05/passwd
acl_file /home/learner/missions/iot-05/acl
EOF
mosquitto -c mosquitto.conf -d
