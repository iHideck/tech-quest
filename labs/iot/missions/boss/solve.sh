#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
cat >watcher.py <<'EOF'
import json

import paho.mqtt.client as mqtt

status = {}
moisture = {}


def summary():
    online = sorted(name for name, state in status.items() if state == "online")
    offline = sorted(name for name, state in status.items() if state == "offline")
    thirsty = [name for name in online if moisture.get(name, 100) < 30]
    return {"online": online, "offline": offline, "thirsty": thirsty}


def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe("lab/iot-boss/farm/+/status", qos=1)
    client.subscribe("lab/iot-boss/farm/+/telemetry")


def on_message(client, userdata, message):
    name, kind = message.topic.split("/")[-2:]
    if kind == "status":
        status[name] = message.payload.decode()
    else:
        moisture[name] = json.loads(message.payload)["moisture"]
    client.publish("lab/iot-boss/summary", json.dumps(summary()), qos=1, retain=True)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect("mqtt", 1883)
client.loop_forever()
EOF
