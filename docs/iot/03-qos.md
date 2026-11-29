# 03 QoS・保持・遺言

IoT のデバイスは、電波の弱い場所や、電池で動く場所に置かれます。メッセージが落ちたり、デバイスが急に消えたりしても困らないしくみが、MQTT には備わっています。この回で、次のことができるようになります。

- QoS 0・1・2 のちがいを、本物のパケットで見る
- 保持メッセージとセッションで、いない間のことを受け取る
- 遺言（Last Will）で、デバイスが落ちたことを知らせる

## しくみ

### QoS（届け方の約束）

**QoS（Quality of Service）** は、メッセージをどこまで確かに届けるかの約束です。送るときに、0・1・2 から選びます。

```mermaid
sequenceDiagram
    participant S as 送り手
    participant B as ブローカー
    Note over S,B: QoS 0　送りっぱなし
    S->>B: PUBLISH
    Note over S,B: QoS 1　受け取りの返事をもらう
    S->>B: PUBLISH（番号 1）
    B-->>S: PUBACK（1 を受け取った）
    Note over S,B: QoS 2　4 回のやりとりで、ちょうど 1 回
    S->>B: PUBLISH（番号 1）
    B-->>S: PUBREC（受け取った）
    S->>B: PUBREL（では、手放します）
    B-->>S: PUBCOMP（済みました）
```

| QoS | 約束 | 起こりうること | 向いているもの |
|---|---|---|---|
| 0 | 多くて 1 回 | 落ちると、それきり届かない | 何度も送る値（1 秒ごとの温度） |
| 1 | 少なくとも 1 回 | 返事が落ちると送り直すので、2 回届くことがある | 落としたくない知らせ（ドアが開いた） |
| 2 | ちょうど 1 回 | やりとりが多いぶん、遅い | 2 回届くと困るもの（押すたびに点く・消えるを切りかえる命令） |

QoS は、送り手からブローカーまでと、ブローカーから受け手までで、別々に決まります。受け手に届くときの QoS は、送り手が選んだ QoS と、受け手が購読のときに選んだ QoS の、低いほうです。

### 保持メッセージとセッション

![図: 左は保持メッセージ。ブローカーがトピックごとに最後の 1 つを棚に取っておき、あとから購読したアプリにすぐ渡す。右は遺言。デバイスがつなぐときに遺言を預け、電池が切れて急に切れると、ブローカーが代わりに offline を出す](images/retain-will.svg)

**保持メッセージ**は、01 で使ったとおり、トピックごとに最後の 1 つだけが棚に残ります。ワイルドカードで購読すると、いくつものトピックの「いまの様子」が一度に届きます。

**セッション**は、ブローカーが受け手ごとに覚えておく記録です。何を購読していたかと、まだ渡していないメッセージが入っています。受け手が名前（クライアント ID）を決め、「セッションを残して」と頼んでおくと、いない間に届いた QoS 1・2 のメッセージを、つなぎ直したときに受け取れます。

### 遺言（Last Will）

**遺言**は、デバイスがつなぐときにブローカーへ預けておくメッセージです。デバイスがあいさつ（DISCONNECT）をせずに切れたら、ブローカーが代わりに送ります。

電源が落ちると、デバイスは切れたことを知らせられません。そこで **キープアライブ（keepalive）** を使います。デバイスは決めた秒数ごとに合図を送り、ブローカーは、その 1.5 倍の時間なにも届かなければ、切れたとみなして遺言を出します。

よく使う組み合わせは、次のとおりです。

1. 遺言は「`offline` を保持で出す」にしておく
2. つながったら、自分で `online` を保持で出す

こうすると、そのトピックを見るだけで、デバイスがいま生きているかが分かります。

## やってみよう

### QoS をパケットで見る

`tshark` で、`lab` と `mqtt` の間を流れるパケットをのぞきながら、QoS 0・1・2 で 1 つずつ送ります。

```bash
tshark -i eth0 -f 'tcp port 1883' -Y mqtt -a duration:8 &
sleep 2
mosquitto_pub -h mqtt -t lab/iot-03/qos -m "QoS 0" -q 0
mosquitto_pub -h mqtt -t lab/iot-03/qos -m "QoS 1" -q 1
mosquitto_pub -h mqtt -t lab/iot-03/qos -m "QoS 2" -q 2
wait $!
```

```text
Capturing on 'eth0'
    4 0.000129667   172.21.0.4 → 172.21.0.3   MQTT 80 Connect Command
    6 0.000248125   172.21.0.3 → 172.21.0.4   MQTT 70 Connect Ack
    8 0.000283417   172.21.0.4 → 172.21.0.3   MQTT 89 Publish Message [lab/iot-03/qos]
    9 0.000302167   172.21.0.4 → 172.21.0.3   MQTT 68 Disconnect Req
   16 0.002346167   172.21.0.4 → 172.21.0.3   MQTT 80 Connect Command
   18 0.002585167   172.21.0.3 → 172.21.0.4   MQTT 70 Connect Ack
   20 0.002634417   172.21.0.4 → 172.21.0.3   MQTT 91 Publish Message (id=1) [lab/iot-03/qos]
   21 0.002704000   172.21.0.3 → 172.21.0.4   MQTT 70 Publish Ack (id=1)
   22 0.002737917   172.21.0.4 → 172.21.0.3   MQTT 68 Disconnect Req
   29 0.004656625   172.21.0.4 → 172.21.0.3   MQTT 80 Connect Command
   31 0.004767083   172.21.0.3 → 172.21.0.4   MQTT 70 Connect Ack
   33 0.004801958   172.21.0.4 → 172.21.0.3   MQTT 91 Publish Message (id=1) [lab/iot-03/qos]
   34 0.004842542   172.21.0.3 → 172.21.0.4   MQTT 70 Publish Received (id=1)
   35 0.004878292   172.21.0.4 → 172.21.0.3   MQTT 70 Publish Release (id=1)
   36 0.004923625   172.21.0.3 → 172.21.0.4   MQTT 70 Publish Complete (id=1)
   37 0.004954750   172.21.0.4 → 172.21.0.3   MQTT 68 Disconnect Req
16 packets captured
```

| オプション | 意味 |
|---|---|
| `-i eth0` | このコンテナのネットワークの口で見張る |
| `-f 'tcp port 1883'` | MQTT のポートだけを取り込む |
| `-Y mqtt` | MQTT として読めたパケットだけを出す |
| `-a duration:8` | 8 秒たったら終わる |

`mosquitto_pub` は、1 回ごとに「つなぐ → 送る → あいさつして切る」をしています。真ん中の送るところを見比べましょう。QoS 0 は `Publish Message` だけ、QoS 1 は `Publish Ack` の返事つき、QoS 2 は 4 つのやりとりです。`(id=1)` は、返事とメッセージを結びつける番号です。左の `172.21.0.4` が `lab`、右の `172.21.0.3` が `mqtt` で、数字は環境によってちがいます。

> [!NOTE]
> `Disconnect Req` は 68 バイトです。ネットワークの包み紙（イーサネット・IP・TCP）を除くと、MQTT の部分はたった 2 バイトです。

### いまの様子の一覧（保持メッセージ）

3 つのデバイスの様子を保持で置いてから、ワイルドカードで購読します。

```bash
mosquitto_pub -h mqtt -t lab/iot-03/devices/fan/status -r -m online
mosquitto_pub -h mqtt -t lab/iot-03/devices/pump/status -r -m offline
mosquitto_pub -h mqtt -t lab/iot-03/devices/light/status -r -m online
mosquitto_sub -h mqtt -t 'lab/iot-03/devices/+/status' -F '%r %t %p' -C 3 -W 5
```

```text
1 lab/iot-03/devices/fan/status online
1 lab/iot-03/devices/pump/status offline
1 lab/iot-03/devices/light/status online
```

`-F` の `%r` は、保持の棚から来たものなら `1`、いま送られたものなら `0` になります。`%t` はトピック、`%p` は中身です。

使い終わった保持メッセージは、中身の無いメッセージで消しておきます。

```bash
for device in fan pump light; do
  mosquitto_pub -h mqtt -t "lab/iot-03/devices/$device/status" -r -n
done
```

### いない間のメッセージを受け取る（セッション）

```bash
mosquitto_sub -h mqtt -t lab/iot-03/orders -q 1 -c -i desk-01 -E
mosquitto_pub -h mqtt -t lab/iot-03/orders -q 1 -m "QoS 1 で送った指示"
mosquitto_pub -h mqtt -t lab/iot-03/orders -q 0 -m "QoS 0 で送った指示"
mosquitto_sub -h mqtt -t lab/iot-03/orders -q 1 -c -i desk-01 -C 1 -W 5 -v
```

```text
lab/iot-03/orders QoS 1 で送った指示
```

1. 1 行目は、名前 `desk-01`（`-i`）で、セッションを残す約束（`-c`）をして QoS 1 で購読し、購読が済んだらすぐ切ります（`-E`）
2. 2・3 行目で、いない間に 2 つ送ります
3. 4 行目で、同じ名前でつなぎ直すと、QoS 1 で送ったほうだけが届きます。この教材のブローカー（Mosquitto のはじめの設定）は、QoS 0 のメッセージを取っておきません

`-c` を付けずに同じ名前でつなぐと、残っていたセッションは消えます。

```bash
mosquitto_sub -h mqtt -t lab/iot-03/orders -i desk-01 -E
```

### 遺言を残して、電源を切る

命令を待つ電球の代わりに、遺言を預けた `mosquitto_sub` を裏で動かします。`kill -9` は、電池を抜いたように、いきなり止めます。

```bash
mosquitto_sub -h mqtt -t lab/iot-03/lamp/set -i lamp --will-topic lab/iot-03/lamp/status --will-payload offline --will-retain &
sleep 1
kill -9 $!
sleep 1
mosquitto_sub -h mqtt -t lab/iot-03/lamp/status -C 1 -W 5 -v
```

```text
lab/iot-03/lamp/status offline
```

電球は何も言えずに消えましたが、ブローカーが預かっていた遺言の `offline` を出しました。保持で出たので、あとから購読しても届きます。`kill -9` ではなく `kill` で止めると、`mosquitto_sub` はあいさつをしてから切るので、遺言は出ません。

```bash
mosquitto_pub -h mqtt -t lab/iot-03/lamp/status -r -n
```

### Python で遺言を残す

ミッションでは、Python の MQTT の道具 **paho-mqtt** でデバイスを書きます。遺言は `will_set` で預けます。つなぐときに預けるので、`connect` より前に書きます。`keepalive=10` は、10 秒ごとに合図を送る約束です。

```python
import paho.mqtt.client as mqtt

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="lamp")
client.will_set("lab/iot-03/lamp/status", "offline", qos=1, retain=True)
client.connect("mqtt", 1883, keepalive=10)
```

保持で送るには、`publish` に `retain=True` を付けます。つながるたびに呼ばれる関数 `on_connect` の中で送ると、切れてつなぎ直したときにも、また `online` を出せます。

```python
def on_connect(client, userdata, flags, reason_code, properties):
    client.publish("lab/iot-03/lamp/status", "online", qos=1, retain=True)


client.on_connect = on_connect
```

## ミッション：遺言を残すデバイス

温室に置くデバイスのプログラム `~/missions/iot-03/device.py` が、書きかけのまま届きました。つながったら `online`、電源が切れたら遺言で `offline` を、どちらも保持メッセージで `lab/iot-03/<デバイスの名前>/status` に出すように仕上げましょう。デバイスの名前は `device-id.txt` にあり、始めるたびに変わります。

採点では、あなたの `device.py` を動かし、`online` が出たら `kill -9` で電源を切って、遺言を確かめます。

```bash
lab start iot-03
cat ~/missions/iot-03/device.py
```

```text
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
```

`TODO` の 2 か所を埋めます。ファイルは `nano ~/missions/iot-03/device.py` で直せます。できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check iot-03
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint iot-03` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

トピックは `STATUS` に用意してあります。「やってみよう」の最後の 2 つの Python を、`STATUS` を使って埋めましょう。

</details>

<details markdown="1">
<summary>答えの例</summary>

`device.py` を、次の中身に書きかえます。

```bash
cd ~/missions/iot-03
cat > device.py <<'EOF'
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
lab check iot-03
```

</details>

## まとめ

| 言葉や書き方 | 意味 |
|---|---|
| QoS 0・1・2 | 送りっぱなし・少なくとも 1 回・ちょうど 1 回 |
| セッション | ブローカーが受け手ごとに覚えておく記録。`-c -i 名前` で残す |
| 遺言（Last Will） | つなぐときに預け、あいさつなしで切れたらブローカーが代わりに出すメッセージ |
| キープアライブ | 合図の間隔。1.5 倍の時間なにも来なければ、切れたとみなされる |
| `-F '%r %t %p'` | 保持の印・トピック・中身を出す |
| `tshark -Y mqtt` | MQTT のパケットを読んで出す |
| `will_set`・`retain=True` | Python で遺言を預ける・保持で送る |

[つぎのレッスンへ →](04-python-device.md)
