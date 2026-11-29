#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
cat >device.py <<'EOF'
from pathlib import Path

import paho.mqtt.client as mqtt

DEVICE_ID = Path(__file__).with_name("device-id.txt").read_text().strip()
STATUS = f"lab/iot-03/{DEVICE_ID}/status"


def on_connect(client, userdata, flags, reason_code, properties):
    print("ブローカーにつながりました")
    client.publish(STATUS, "online", qos=1, retain=True)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=DEVICE_ID)
client.on_connect = on_connect
client.will_set(STATUS, "offline", qos=1, retain=True)
client.connect("mqtt", 1883, keepalive=10)
client.loop_forever()
EOF
