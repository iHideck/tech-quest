# 04 Python でデバイスを作る

本物のデバイスやサーバーでは、人がコマンドを打つ代わりに、プログラムが値を測って送り、届いた値で判断します。この回で、次のことができるようになります。

- paho-mqtt で、つなぐ・送る・受け取るを書く
- JSON で、いくつもの値を 1 つのメッセージにまとめる
- 受け取った値で判断して、別のトピックに知らせる

## しくみ

![図: sensor.py は温度を測り、json.dumps で JSON の文字にして送る。ブローカーを通って届くと、monitor.py の on_message が呼ばれ、json.loads で辞書に戻して、しきい値と比べる。超えていたら知らせを送り、スマホに届く](images/python-device.svg)

### JSON

**JSON** は、`{"temperature": 31.2, "humidity": 40}` のように、名前と値の組を文字で表す書き方です。MQTT のメッセージの中身はただのバイト列なので、いくつもの値を 1 つにまとめて送るときに使います。

Python では、`json.dumps` で辞書を JSON の文字に、`json.loads` で JSON の文字を辞書に変えます。

```python
import json

payload = json.dumps({"temperature": 31.2, "humidity": 40})
data = json.loads(payload)
print(data["temperature"])
```

### コールバックとループ

**paho-mqtt** は、Python で MQTT を使うための道具です。何かが起きたときに paho-mqtt が呼んでくれる関数を、**コールバック**と呼びます。

| コールバック | 呼ばれるとき |
|---|---|
| `on_connect` | ブローカーにつながったとき（つなぎ直したときも） |
| `on_message` | 購読しているトピックに、メッセージが届くたび |

ネットワークの読み書きは、**ループ**が回します。

| 書き方 | 動き |
|---|---|
| `client.loop_forever()` | ここでループを回し続ける。受けるだけのプログラムに向く |
| `client.loop_start()` | ループを裏で回し、こちらは次の行へ進む。自分で送り続けるプログラムに向く |

## やってみよう

### 送る側：センサー

5 つの温度を、1 秒ごとに JSON で送るセンサーを作ります。

```bash
mkdir -p ~/iot04
cd ~/iot04
cat > sensor.py <<'EOF'
import json
import time

import paho.mqtt.client as mqtt

READINGS = [24.5, 25.1, 29.3, 26.0, 31.2]

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect("mqtt", 1883)
client.loop_start()

for temperature in READINGS:
    payload = json.dumps({"temperature": temperature, "humidity": 40})
    client.publish("lab/iot-04/demo/room", payload, qos=1).wait_for_publish()
    print("送りました", payload)
    time.sleep(1)

client.disconnect()
client.loop_stop()
EOF
```

- `mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)` は、新しい形のコールバックを使う、と伝えて作ります
- `loop_start()` で裏にループを回し、`for` の中で送り続けます
- `wait_for_publish()` は、QoS 1 の返事（PUBACK）が来るまで待ちます
- 最後に `disconnect()` であいさつして切り、`loop_stop()` でループを止めます

### 受ける側：見張り

届いた温度が 28 度を超えたら「暑すぎます」と出す見張りを作ります。

```bash
cat > monitor.py <<'EOF'
import json

import paho.mqtt.client as mqtt

LIMIT = 28.0


def on_connect(client, userdata, flags, reason_code, properties):
    print("つながりました。購読します")
    client.subscribe("lab/iot-04/demo/+", qos=1)


def on_message(client, userdata, message):
    device = message.topic.split("/")[-1]
    temperature = json.loads(message.payload)["temperature"]
    if temperature > LIMIT:
        print(f"{device}: {temperature} 度。暑すぎます")
    else:
        print(f"{device}: {temperature} 度。ちょうどよい")


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect("mqtt", 1883)
client.loop_forever()
EOF
```

- 購読は `on_connect` の中でします。つなぎ直したときにも、購読し直せるからです
- `message.topic` はトピック、`message.payload` は中身（バイト列）です
- `message.topic.split("/")[-1]` は、トピックを `/` で分けた最後の段、つまりデバイスの名前です

### 動かす

見張りを裏で動かしておき、センサーを動かします。

```bash
python3 monitor.py &
sleep 2
python3 sensor.py
kill %1
```

```text
つながりました。購読します
room: 24.5 度。ちょうどよい
送りました {"temperature": 24.5, "humidity": 40}
room: 25.1 度。ちょうどよい
送りました {"temperature": 25.1, "humidity": 40}
room: 29.3 度。暑すぎます
送りました {"temperature": 29.3, "humidity": 40}
room: 26.0 度。ちょうどよい
送りました {"temperature": 26.0, "humidity": 40}
room: 31.2 度。暑すぎます
送りました {"temperature": 31.2, "humidity": 40}
```

2 つのプログラムが同じ画面に書くので、行の順は入れかわることがあります。

### 受け取ったら、送る

`on_message` の中でも `client.publish` で送れます。届いた値で判断して、別のトピックに知らせを出すのは、IoT でよく使う形です。

```python
def on_message(client, userdata, message):
    client.publish("lab/iot-04/demo/notice", "見張りが受け取りました", qos=1)
```

> [!WARNING]
> 知らせのトピックを、自分が購読しているフィルターに合う名前にすると、自分の知らせをまた受け取ってしまいます。知らせは、購読しているトピックとは別の枝に出しましょう。

## ミッション：異常を知らせる見張り番

温度センサーが何台も、`lab/iot-04/sensors/<デバイスの名前>` に JSON を送ってきます。温度がしきい値を超えたら知らせる見張り番 `~/missions/iot-04/guard.py` を作りましょう。

- しきい値は `~/missions/iot-04/config.json` の `threshold` にあり、始めるたびに変わります
- 温度（`temperature`）がしきい値を超えたら、`lab/iot-04/alerts/<デバイスの名前>` に知らせを送ります
- 知らせの中身は、その温度を `temperature` に入れた JSON にします

採点では、あなたの `guard.py` を動かし、しきい値の上と下の値を混ぜて送り、知らせが正しい台にだけ届くかを確かめます。

```bash
lab start iot-04
cat ~/missions/iot-04/config.json
```

```text
{"threshold": 33.5}
```

できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check iot-04
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint iot-04` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`monitor.py` が土台になります。購読するトピックを `lab/iot-04/sensors/+` にし、`print` の代わりに `client.publish` で知らせます。

</details>

<details markdown="1">
<summary>答えの例</summary>

しきい値を `config.json` から読み、超えたときだけ知らせます。

```bash
cd ~/missions/iot-04
cat > guard.py <<'EOF'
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
lab check iot-04
```

`json.load` は、ファイルから JSON を読みます（`json.loads` は文字から読みます）。

</details>

## まとめ

| 書き方 | すること |
|---|---|
| `mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)` | クライアントを作る |
| `client.connect("mqtt", 1883)` | ブローカーにつなぐ |
| `client.publish(トピック, 中身, qos=1)` | 送る。`retain=True` で保持 |
| `client.subscribe(フィルター, qos=1)` | 購読する。`on_connect` の中で呼ぶ |
| `on_connect`・`on_message` | つながったとき・届いたときに呼ばれるコールバック |
| `loop_forever()`・`loop_start()` | ループを回し続ける・裏で回す |
| `json.dumps`・`json.loads`・`json.load` | 辞書を JSON の文字に・文字を辞書に・ファイルを辞書に |

[つぎのレッスンへ →](05-security.md)
