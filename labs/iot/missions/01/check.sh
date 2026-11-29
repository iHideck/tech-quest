#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/iot/lib/mqtt.sh
source "$LABS_DIR/iot/lib/mqtt.sh"

secret="/var/lib/lab/$MISSION_ID/word"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
reply="$(retained lab/iot-01/reply)"
[ -n "$reply" ] || fail "lab/iot-01/reply に保持メッセージがありません。mosquitto_pub に -r を付けて送ってください"
if [ "$reply" != "$(cat "$secret")" ]; then
  fail "lab/iot-01/reply の「$reply」は合言葉ではありません。lab/iot-01/orders を受け取り直してください"
fi
ok "合言葉を、保持メッセージで lab/iot-01/reply に届けました"
