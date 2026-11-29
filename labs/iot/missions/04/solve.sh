#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
cat >guard.py <<'EOF'
import json

import paho.mqtt.client as mqtt

with open("config.json") as file:
    THRESHOLD = json.load(file)["threshold"]


def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe("lab/iot-04/sensors/+", qos=1)


def on_message(client, userdata, message):
    device = message.topic.split("/")[-1]
    temperature = json.loads(message.payload)["temperature"]
    if temperature > THRESHOLD:
        alert = json.dumps({"device": device, "temperature": temperature})
        client.publish(f"lab/iot-04/alerts/{device}", alert, qos=1)
        print("知らせました", alert)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect("mqtt", 1883)
client.loop_forever()
EOF
