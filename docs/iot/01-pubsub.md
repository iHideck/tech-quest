# 01 IoT と Pub/Sub

**IoT（Internet of Things、モノのインターネット）** は、身の回りのモノがネットにつながり、測った値や命令をやりとりするしくみです。この回で、次のことができるようになります。

- IoT の全体の形（デバイス・ゲートウェイ・ブローカー・アプリ）を説明する
- 「要求と応答」と「Pub/Sub」のちがいを知る
- `mosquitto_pub` で送り、`mosquitto_sub` で受け取る

## しくみ

### IoT の全体の形

![図: 現場の温度センサー・ドアのセンサー・電球が、ゲートウェイを通ってクラウドのブローカーとつながる。測った値はブローカーからスマホ・ダッシュボード・自動のしくみに配られ、命令は逆の向きに届く](images/iot-overview.svg)

- **デバイス**は、測ったり動いたりするモノです。温度センサー・ドアのセンサー・電球などです
- **ゲートウェイ（gateway）** は、近くのデバイスをまとめて、ネットにつなぐ中継ぎです。家の Wi-Fi のルーターや、工場の小さなコンピューターがこの役をします
- **ブローカー（broker）** は、メッセージを受け取って、欲しい相手に配る郵便局です。この教材では、`mqtt` という名前のコンピューターで、Mosquitto というブローカーが動いています
- **アプリ**は、値を見たり、グラフにしたり、デバイスに命令を出したりします

### 要求と応答、Pub/Sub

![図: 左の要求と応答では、アプリがサーバーに「温度は？」と何度も聞く。右の Pub/Sub では、センサーがブローカーに 1 回送るだけで、購読していたスマホ・PC・エアコンのすべてに届く](images/request-vs-pubsub.svg)

Web でおなじみの **要求と応答（request/response）** では、聞いた人にだけ答えが返ります。新しい値を知りたければ、何度も聞き直します。

**Pub/Sub（publish/subscribe）** では、送り手はメッセージに **トピック（topic）** という宛名を付けて、ブローカーに送るだけです。受け手は、欲しいトピックを先にブローカーに伝えておきます。これを **購読（subscribe）** と呼びます。

- 送り手と受け手は、おたがいを知りません。どちらもブローカーだけを知っています
- 1 つのメッセージが、そのトピックを購読しているすべての受け手に届きます
- 受け手は聞き直さなくても、新しい値が来たときに届きます

### MQTT・HTTP・CoAP

**MQTT** は、Pub/Sub でメッセージを運ぶ決まり（プロトコル）です。IoT では、ほかに HTTP と CoAP もよく使われます。

| | MQTT | HTTP | CoAP |
|---|---|---|---|
| やりとりの形 | Pub/Sub（ブローカーを通す） | 要求と応答 | 要求と応答（値の変化を見張る使い方もある） |
| 下で使う決まり | TCP | TCP | UDP |
| 毎回付く見出し | 2 バイトから | 文字で書くので大きい | 4 バイト |
| ポートの番号 | 1883（暗号ありは 8883） | 80（暗号ありは 443） | 5683（暗号ありは 5684） |
| 向いている場面 | たくさんのデバイスから集める・配る | Web のページや API | 電池や計算の力がとても小さい機器 |

この教材のコンテナで測ると、MQTT で `23.5` を送るパケットは、トピックの名前を入れても 35 バイトでした。HTTP で `web` に聞いたときは、答えの見出しだけで 200 バイトを超えました。小さな値を何度も送る IoT では、この差が電池や回線の負担になります。

## やってみよう

### ブローカーに聞いてみる

```bash
mosquitto_sub -h mqtt -t '$SYS/broker/version' -C 1
```

```text
mosquitto version 2.0.23
```

版の数字は、ブローカーを新しくすると変わります。`mosquitto_sub` は、トピックを購読して、届いたメッセージを画面に出すコマンドです。

| オプション | 意味 |
|---|---|
| `-h mqtt` | つなぐブローカー（host） |
| `-t …` | 購読するトピック |
| `-C 1` | 1 つ受け取ったら終わる（count） |

`$SYS` で始まるトピックには、ブローカーが自分の様子を出しています。`$` がシェルに変数とまちがえられないよう、`' '` でくくります。

### 受け手を待たせて、送る

受け手を裏で待たせておき、そこへ送ります。

```bash
mosquitto_sub -h mqtt -t lab/iot-01/hello -C 1 -W 10 &
sleep 1
mosquitto_pub -h mqtt -t lab/iot-01/hello -m "はじめてのメッセージ"
wait $!
```

```text
はじめてのメッセージ
```

1. 行の最後の `&` で、受け手を裏に回します。`-W 10` は「10 秒待っても来なければあきらめる」です
2. `sleep 1` で、購読がブローカーに届くまで 1 秒待ちます
3. `mosquitto_pub` が、トピック `lab/iot-01/hello` にメッセージ（`-m`）を送ります
4. `wait $!` で、裏の受け手が終わるのを待ちます。`$!` は、最後に裏に回したものの番号です

### 1 つ送ると、みんなに届く

受け手を 2 つにしてみましょう。`-F` は出し方の型で、`%p` のところにメッセージの中身が入ります。

```bash
mosquitto_sub -h mqtt -t lab/iot-01/door -C 1 -W 10 -F 'スマホ: %p' &
mosquitto_sub -h mqtt -t lab/iot-01/door -C 1 -W 10 -F '見守りの PC: %p' &
sleep 1
mosquitto_pub -h mqtt -t lab/iot-01/door -m "ドアが開きました"
wait
```

```text
スマホ: ドアが開きました
見守りの PC: ドアが開きました
```

送り手は 1 回送っただけですが、2 つの受け手の両方に届きました。出る順は、入れかわることがあります。

### トピックがちがうと届かない

<!-- doctest: fails -->
```bash
mosquitto_sub -h mqtt -t lab/iot-01/door -C 1 -W 3 &
sleep 1
mosquitto_pub -h mqtt -t lab/iot-01/window -m "窓が開きました"
wait $!
```

```text
Timed out
```

受け手が購読しているのは `lab/iot-01/door` なので、`lab/iot-01/window` へのメッセージは届きません。3 秒たって `Timed out` と出て終わります。

### あとから来た人にも渡す（保持メッセージ）

ふつうのメッセージは、送ったときに購読している人にしか届きません。`-r` を付けて送ると、ブローカーが最後の 1 つを取っておき、あとから購読した人にもすぐ渡します。これを **保持メッセージ（retained message）** と呼びます。

```bash
mosquitto_pub -h mqtt -t lab/iot-01/room/temperature -r -m "23.5"
mosquitto_sub -h mqtt -t lab/iot-01/room/temperature -C 1 -W 5 -v
```

```text
lab/iot-01/room/temperature 23.5
```

送ったあとに購読したのに、届きました。`-v` を付けると、トピックも並べて出ます。

同じトピックに保持で送り直すと、取っておく値が入れかわります。中身の無いメッセージ（`-n`）を保持で送ると、取っておいた値が消えます。

```bash
mosquitto_pub -h mqtt -t lab/iot-01/room/temperature -r -m "24.0"
mosquitto_sub -h mqtt -t lab/iot-01/room/temperature -C 1 -W 5 -v
mosquitto_pub -h mqtt -t lab/iot-01/room/temperature -r -n
```

```text
lab/iot-01/room/temperature 24.0
```

> [!TIP]
> 保持メッセージは「いまの様子」を知らせるのに向いています。スマホのアプリを開いた瞬間に、最後の温度がすぐに出せるからです。

## ミッション：最初のメッセージを届けよ

司令部から、トピック `lab/iot-01/orders` に合言葉が届いています。合言葉を受け取り、トピック `lab/iot-01/reply` に送り返しましょう。採点は、あとから受け取りに来ます。合言葉は、始めるたびに変わります。

```bash
lab start iot-01
```

できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check iot-01
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint iot-01` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

合言葉は、保持メッセージで置いてあります。`mosquitto_sub -h mqtt -t lab/iot-01/orders -C 1 -W 5` で受け取れます。

</details>

<details markdown="1">
<summary>答えの例</summary>

受け取った合言葉を変数に入れて、そのまま保持で送ります。`$(…)` は、コマンドの出力をその場に入れる書き方です。

```bash
word="$(mosquitto_sub -h mqtt -t lab/iot-01/orders -C 1 -W 5)"
echo "$word"
mosquitto_pub -h mqtt -t lab/iot-01/reply -r -m "$word"
lab check iot-01
```

</details>

## まとめ

| コマンドや言葉 | 意味 |
|---|---|
| ブローカー | メッセージを受け取って、購読している相手に配る |
| トピック | メッセージの宛名。`lab/iot-01/door` のように `/` で区切る |
| `mosquitto_sub -h mqtt -t トピック` | 購読して、届いたものを出す。`-C` 数・`-W` 秒・`-v` トピックも出す |
| `mosquitto_pub -h mqtt -t トピック -m 中身` | 送る。`-r` で保持、`-r -n` で保持を消す |
| 保持メッセージ | ブローカーが取っておき、あとから購読した人にも渡す最後の 1 つ |
| `&`・`wait $!` | 裏に回す・裏に回したものが終わるのを待つ |

[つぎのレッスンへ →](02-topics.md)
