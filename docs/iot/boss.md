# ボス戦：スマート農場を見守れ

夜明け前のスマート農場で、見張り役のプログラムが止まってしまいました。温室のデバイスのうち何台かは、夜のうちに電池が切れています。朝の水やりの前に、農場の様子を 1 つのトピックにまとめて出す、新しい見張り役を作りましょう。

![図: 6 つの温室のデバイスのうち 4 つは online で土の水分を送り、2 つは遺言の offline が残っている。watcher.py は様子と水分を集めて、online・offline・thirsty の 3 つの並びにまとめ、lab/iot-boss/summary に保持で出す](images/farm.svg)

## 農場のトピック

| トピック | 中身 |
|---|---|
| `lab/iot-boss/farm/<名前>/status` | `online` か `offline`。保持で出ていて、電池が切れると遺言で `offline` になる |
| `lab/iot-boss/farm/<名前>/telemetry` | `{"moisture": 22.4, "temperature": 21.3}`。土の水分（%）と気温を、1 秒ごとに送る |
| `lab/iot-boss/farm/<名前>/command` | `water` を送ると、その温室に水がまかれる |

温室の名前は、始めるたびに変わります。

## 出すまとめ

`lab/iot-boss/summary` に、次の形の JSON を、保持メッセージで出します。

```json
{"online": ["basil-7", "tomato-3"], "offline": ["berry-1"], "thirsty": ["tomato-3"]}
```

| 名前 | 中身 |
|---|---|
| `online` | 様子が最後に `online` だった温室の名前 |
| `offline` | 様子が最後に `offline` だった温室の名前 |
| `thirsty` | `online` のうち、最後に届いた水分（`moisture`）が 30 より小さい温室の名前 |

様子や水分が変わったら、すぐに出し直します。並びの中の順は問いません。

## 使う技

| 技 | 覚えたレッスン |
|---|---|
| ワイルドカードで、たくさんの温室をまとめて購読する | [02 トピックとワイルドカード](02-topics.md) |
| 保持メッセージで今の様子を知り、遺言で落ちたことを知る | [03 QoS・保持・遺言](03-qos.md) |
| Python で受け取り、JSON を読み書きして、別のトピックに出す | [04 Python でデバイスを作る](04-python-device.md) |

## ミッション：スマート農場を見守れ

まず、農場を動かします。

```bash
lab start iot-boss
```

温室の様子は保持で出ているので、購読するとすぐ届きます。

```bash
mosquitto_sub -h mqtt -t 'lab/iot-boss/farm/+/status' -v -C 6 -W 5
```

```text
lab/iot-boss/farm/melon-3/status online
lab/iot-boss/farm/basil-1/status online
lab/iot-boss/farm/berry-3/status online
lab/iot-boss/farm/onion-1/status online
lab/iot-boss/farm/pepper-5/status offline
lab/iot-boss/farm/tomato-8/status offline
```

水分は、動いている温室から 1 秒ごとに届きます。

```bash
mosquitto_sub -h mqtt -t 'lab/iot-boss/farm/+/telemetry' -v -C 4 -W 5
```

```text
lab/iot-boss/farm/melon-3/telemetry {"moisture": 19.4, "temperature": 19.1}
lab/iot-boss/farm/basil-1/telemetry {"moisture": 23.2, "temperature": 21.8}
lab/iot-boss/farm/berry-3/telemetry {"moisture": 70.3, "temperature": 21.2}
lab/iot-boss/farm/onion-1/telemetry {"moisture": 69.6, "temperature": 15.9}
```

見張り役を `~/missions/iot-boss/watcher.py` に作りましょう。作ったら、裏で動かして、`lab/iot-boss/summary` を購読して確かめます。`mosquitto_pub` で温室に `water` を送ると、まとめが変わるはずです。

採点では、あなたの `watcher.py` を動かし、温室の電池を切ったり、水をまいたり、電池を替えて戻したりします。そのたびに、まとめが正しく変わるかを確かめます。採点の前に、自分で動かしている `watcher.py` は止めておきます。

<!-- doctest: fails -->
```bash
lab check iot-boss
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint iot-boss` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`lab/iot-boss/farm/+/status` と `lab/iot-boss/farm/+/telemetry` の 2 つを購読し、温室の名前ごとに、最後の様子と最後の水分を辞書に覚えておきます。メッセージが届くたびに、辞書からまとめを作り直して出します。

</details>

<details markdown="1">
<summary>答えの例</summary>

様子と水分を 2 つの辞書に覚え、届くたびにまとめを作り直して、保持で出します。トピックの後ろの 2 段が、温室の名前と、届いたものの種類です。

```bash
cd ~/missions/iot-boss
cat > watcher.py <<'EOF'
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
```

裏で動かして、まとめを見てみます。

```bash
python3 watcher.py &
sleep 3
mosquitto_sub -h mqtt -t lab/iot-boss/summary -C 1 -W 5
```

```text
{"online": ["basil-1", "berry-3", "melon-3", "onion-1"], "offline": ["pepper-5", "tomato-8"], "thirsty": ["basil-1", "melon-3"]}
```

止めてから、採点します。

```bash
kill %1
sleep 1
lab check iot-boss
```

</details>

## クリアしたら

これで、IoT・MQTT のコースは制覇です。[MQTT の遊び場](playground.md)で、ワイルドカード・QoS・保持・遺言を、もう一度動かして確かめてみましょう。

[コースの入口へ戻る](README.md)
