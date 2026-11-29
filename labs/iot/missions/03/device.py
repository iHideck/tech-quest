"""遺言を残すデバイス。lab check iot-03 が動かして、途中で電源を切る。"""

from pathlib import Path

import paho.mqtt.client as mqtt

DEVICE_ID = Path(__file__).with_name("device-id.txt").read_text().strip()
STATUS = f"lab/iot-03/{DEVICE_ID}/status"


def on_connect(client, userdata, flags, reason_code, properties):
    print("ブローカーにつながりました")
    # TODO: STATUS に online を、保持メッセージで送る


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=DEVICE_ID)
client.on_connect = on_connect
# TODO: 電源が切れたら STATUS に offline が保持で出るよう、遺言を残す
client.connect("mqtt", 1883, keepalive=10)
client.loop_forever()
