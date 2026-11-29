# 02 トピックとワイルドカード

工場には、たくさんのセンサーがあります。トピックの名前をうまく付けると、その中から欲しい値だけをまとめて受け取れます。この回で、次のことができるようになります。

- トピックを、`/` で区切った木として読む
- `+` と `#` で、たくさんのトピックをまとめて購読する
- あとで困らないトピックの名前を付ける

## しくみ

### トピックは木

![図: lab/iot-02/factory の下に line1 と line2 があり、その下に機械、その下に温度などの測るものが並ぶ。…/+/+/temperature は 3 つの温度に、…/line2/# は line2 の下のすべてに合う](images/topic-tree.svg)

トピックは、`/` で区切った **段（レベル）** の並びです。たとえば `lab/iot-02/factory/line2/oven/temperature` は 6 段で、「工場の、ライン 2 の、オーブンの、温度」と大きいものから小さいものへ読みます。

### ワイルドカード

購読するときに書くトピックを、**フィルター**と呼びます。フィルターにだけ、**ワイルドカード**（何にでも合う記号）を使えます。

| 記号 | 意味 |
|---|---|
| `+` | ちょうど 1 段ぶん、何でも合う |
| `#` | その段から下のすべてに合う。0 段でもよいので、`a/#` は `a` 自身にも合う |

図の工場で試すと、次のようになります（先頭の `lab/iot-02/factory` は `…` と書きます）。

| フィルター | 届く | 届かない |
|---|---|---|
| `…/+/status` | `…/line1/status`・`…/line2/status` | `…/line2/oven/temperature`（段の数がちがう） |
| `…/+/+/temperature` | 3 つの温度 | `…/line2/oven/humidity`（6 段目がちがう） |
| `…/line2/#` | `line2` の下のすべて | `…/line1/status`（4 段目がちがう） |

書き方の決まりがあります。

- `+` と `#` は、1 段まるごとに書きます。`line+` のような書き方はできません
- `#` は、いちばん最後の段にだけ置けます
- 送るとき（`mosquitto_pub`）は、ワイルドカードを使えません
- `#` だけのフィルターは、すべてのメッセージに合います。ただし、`$SYS` のように `$` で始まるトピックは入りません

### 名前の付け方のこつ

- **大きいものから小さいものへ並べる**。場所 → 機械 → 測るもの、の順にすると、「この場所の全部」も「全部の場所のこれ」も、ワイルドカード 1 つで取れます
- **先頭に `/` を付けない**。`/factory` は、1 段目が空の名前になり、まちがいの元です
- **空白や日本語を避ける**。使えはしますが、打ちまちがいや、道具ごとの扱いのちがいで困ります
- **大文字と小文字をそろえる**。`Line2` と `line2` は、別のトピックです
- **様子と命令を分ける**。電球なら、いまの様子は `…/lamp/state`、命令は `…/lamp/set` のように、別の名前にします

## やってみよう

### 工場を動かす

練習の工場を動かします。機械のセンサーが、7 つの値を 1 秒ごとに送り続けます。

```bash
python3 /labs/iot/factory.py &
```

```text
工場が動き出しました。lab/iot-02/factory/… に、1 秒ごとに 7 個の値を送ります
```

### ぜんぶ見る（#）

```bash
mosquitto_sub -h mqtt -t 'lab/iot-02/factory/#' -v -C 7 -W 10
```

```text
lab/iot-02/factory/line1/press/temperature 61.1
lab/iot-02/factory/line1/press/vibration 1.2
lab/iot-02/factory/line1/status running
lab/iot-02/factory/line2/oven/temperature 182.0
lab/iot-02/factory/line2/oven/humidity 12.0
lab/iot-02/factory/line2/cooler/temperature 3.7
lab/iot-02/factory/line2/status running
```

木のすべての枝の値が届きました。値は少しずつゆれるので、数は毎回ちがいます。

> [!TIP]
> フィルターは `' '` でくくる癖を付けましょう。`#` を単語の頭に書くと、シェルは「ここから後ろはコメント（読まなくてよいメモ）」と受け取ってしまいます。

### 1 本のラインだけ（#）

```bash
mosquitto_sub -h mqtt -t 'lab/iot-02/factory/line1/#' -v -C 3 -W 10
```

```text
lab/iot-02/factory/line1/press/temperature 61.2
lab/iot-02/factory/line1/press/vibration 1.3
lab/iot-02/factory/line1/status running
```

### どのラインでも（+）

```bash
mosquitto_sub -h mqtt -t 'lab/iot-02/factory/+/status' -v -C 2 -W 10
```

```text
lab/iot-02/factory/line1/status running
lab/iot-02/factory/line2/status running
```

`+` は、4 段目が `line1` でも `line2` でも合います。ラインが増えても、フィルターを書きかえずに済みます。

### 組み合わせる

`+` は、いくつでも使えます。「どのラインの、どの機械でも、温度だけ」は次のように書きます。

```bash
mosquitto_sub -h mqtt -t 'lab/iot-02/factory/+/+/temperature' -v -C 3 -W 10
```

```text
lab/iot-02/factory/line1/press/temperature 61.1
lab/iot-02/factory/line2/oven/temperature 181.8
lab/iot-02/factory/line2/cooler/temperature 3.8
```

### 書きまちがえると

`+` を段の途中に書くと、ブローカーにつなぐ前に断られます。

<!-- doctest: fails -->
```bash
mosquitto_sub -h mqtt -t 'lab/iot-02/factory/line+/status' -C 1 -W 3
```

```text
Error: Invalid subscription topic 'lab/iot-02/factory/line+/status', are all '+' and '#' wildcards correct?
```

### 工場を止める

`%1` は、このシェルで 1 番目に裏に回したもの（工場）です。

```bash
kill %1
```

## ミッション：ライン 2 の温度だけを集めろ

夜の工場で、ライン 2 の温度を見張る表示盤を作ります。`lab start` すると、毎回ちがう機械が並んだ夜の工場が、`lab/iot-02/night` の下に値を送り始めます。

1. ライン 2 の温度だけが届くフィルターを、`~/missions/iot-02/filter.txt` に 1 行で書く
2. そのフィルターで集めた中で、いちばん熱い機械の名前（トピックの 5 段目）を、`~/missions/iot-02/hottest.txt` に書く

湿度や目標の温度、ほかのラインの温度が混ざると、不合格です。

```bash
lab start iot-02
```

できたと思ったら、採点します。

<!-- doctest: fails -->
```bash
lab check iot-02
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint iot-02` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

まず `#` で、工場の木の形を見ましょう。ライン 2 にどんな機械があり、何を測っているかが分かります。

</details>

<details markdown="1">
<summary>答えの例</summary>

木の形を見てから、フィルターを書きます。

```bash
cd ~/missions/iot-02
mosquitto_sub -h mqtt -t 'lab/iot-02/night/#' -v -C 20 -W 10
echo 'lab/iot-02/night/line2/+/temperature' > filter.txt
```

そのフィルターで 12 個受け取り、値の順に並べて、いちばん熱い機械の名前を取り出します。

```bash
mosquitto_sub -h mqtt -t "$(cat filter.txt)" -v -C 12 -W 10 | sort -k 2 -n | tail -n 1 | cut -d / -f 5 > hottest.txt
cat hottest.txt
lab check iot-02
```

`sort -k 2 -n` は 2 つ目の欄（値）を数として小さい順に並べ、`tail -n 1` は最後の 1 行を、`cut -d / -f 5` は `/` で区切った 5 つ目を取り出します。

</details>

## まとめ

| 言葉や書き方 | 意味 |
|---|---|
| 段（レベル） | トピックを `/` で区切った 1 つ 1 つ |
| フィルター | 購読するときに書くトピック。ワイルドカードを使える |
| `+` | ちょうど 1 段ぶん、何でも |
| `#` | その段から下のすべて。最後の段にだけ置ける |
| `' '` | フィルターをくくって、シェルに `#` をコメントと思わせない |
| 名前のこつ | 大きいものから小さいものへ。先頭に `/` を付けない。様子と命令を分ける |

[つぎのレッスンへ →](03-qos.md)
