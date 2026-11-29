#!/usr/bin/env bash
# device.py を動かし、online が出たら電源を切って（kill -9）、遺言の offline を確かめる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
# shellcheck source=labs/iot/lib/mqtt.sh
source "$LABS_DIR/iot/lib/mqtt.sh"

require_workdir
secret="/var/lib/lab/$MISSION_ID/device-id"
[ -f "$secret" ] || fail "準備の記録がありません。lab reset $MISSION_ID でやり直してください"
[ -f "$WORK_DIR/device.py" ] || fail "device.py がありません。lab reset $MISSION_ID で作り直せます"
refuse_if_running device.py
topic="lab/iot-03/$(cat "$secret")/status"

# 保持かどうかに関わらず、届いたものをすべて書き残す。保持し忘れを見分けるのに使う
live="$(mktemp)"
clear_retained "$topic"
mosquitto_sub -h "$MQTT_HOST" -t "$topic" -F '%p' -W 30 >"$live" 2>/dev/null &
watcher=$!
cleanup() {
  stop_learner
  kill "$watcher" 2>/dev/null || true
  rm -f "$live" "${LEARNER_LOG:-}"
}
trap cleanup EXIT
sleep 1

start_learner python3 device.py
state=""
for _ in $(seq 10); do
  state="$(retained "$topic")"
  [ "$state" = online ] && break
  learner_alive || fail "device.py が止まりました（$(learner_output)）。python3 device.py で動かすと、くわしく見られます"
done
if [ "$state" != online ]; then
  if grep -qx online "$live"; then
    fail "online は届きましたが、保持になっていません。publish に retain=True を付けてください"
  fi
  fail "$topic に online が届きません。on_connect の中で、STATUS に online を送ってください"
fi
ok "つながると、$topic に online が保持で出ました"

stop_learner
for _ in $(seq 5); do
  state="$(retained "$topic")"
  [ "$state" = offline ] && break
done
if [ "$state" != offline ]; then
  if grep -qx offline "$live"; then
    fail "遺言の offline は届きましたが、保持になっていません。will_set に retain=True を付けてください"
  fi
  fail "電源が切れても offline が届きません。client.connect より前に、client.will_set で遺言を残してください"
fi
ok "電源が切れると、遺言の offline が保持で出ました"
