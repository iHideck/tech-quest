# 02 センサーとノイズ

ロボットは、センサーで世界を測ります。でも、測った値はいつも少しずつずれています。この回で、次のことができるようになります。

- カメラ・LiDAR・IMU・エンコーダー・GPS が、何を測り、何が苦手かを説明する
- 測った値のずれを、ノイズ（ばらつき）とかたより（決まったずれ）に分けて考える
- 移動平均・指数平滑・カルマンフィルターで、ずれを減らす

## しくみ

### ロボットのおもなセンサー

![図: 車輪で走るロボットに付いた 5 つのセンサー。GPS は衛星の電波から位置、LiDAR は光が壁まで往復する時間から距離、カメラは光の色と明るさから画像、IMU は加速度と回る速さ、エンコーダーは車輪が回った量から進んだ距離を測る](images/sensors.svg)

どのセンサーにも、得意なことと苦手なことがあります。だから、ロボットはいくつものセンサーを組み合わせます。

| センサー | 測るもの | 得意 | 苦手 |
|---|---|---|---|
| カメラ | 光の色と明るさ（画像） | 物の色・形・文字が分かる | 暗い所や逆光。1 台では距離が分かりにくい |
| LiDAR（ライダー） | 光を当てて、はね返るまでの時間から距離 | 距離が正確。暗くても測れる | 雨や霧。ガラスや黒い物 |
| IMU | 加速度と、回る速さ | 速く測れる。傾きが分かる | 足し合わせて位置を出すと、ずれがたまる |
| エンコーダー | 車輪やモーターが回った量 | 進んだ距離と速さが分かる | 車輪がすべると狂う |
| GPS | 衛星の電波から、地球の上の位置 | 外の広い場所で位置が分かる | 屋内やビルの間。ずれが大きい |

### ノイズとかたより

![図: 左はノイズ。測った値が本当の値のまわりに上下にばらつき、平均すると本当の値に近づく。右はかたより。測った値がいつも同じ向きにずれ、平均しても消えない](images/noise-bias.svg)

測った値のずれには、2 つの種類があります。

- **ノイズ**（noise）は、測るたびに上下にばらつくずれです。何回も測って平均すると、小さくなります
- **かたより**（bias）は、いつも同じ向きにずれる、決まったずれです。平均しても消えません。本当の値が分かっている物を測り、その差を引いて直します。これを**校正**（calibration）と呼びます

### フィルターで本当の値を見積もる

**フィルター**（filter）は、ばらついた値から、本当の値に近い見積もりを作る計算です。ロボットは先の値を知らないので、今までに測った値だけで見積もります。

| フィルター | 計算 | 弱いところ |
|---|---|---|
| 移動平均 | 最近の N 回の平均 | N が大きいと、動いたときに遅れる |
| 指数平滑 | 見積もりを、測った値の方へ α の割合だけ寄せる | α が小さいと遅れ、大きいとばらつく |
| カルマンフィルター | 動いた分を足す「予測」と、測った値に寄せる「補正」をくり返す | 計算が少し多い |

![図: 予測の山と、測った値の山を合わせると、その間に、どちらよりも細い補正後の山ができる。寄せる割合 k は p ÷ (p + r) で決まる](images/kalman.svg)

**カルマンフィルター**（Kalman filter）は、見積もり x と、その不確かさ p を持ち続けます。測るたびに、次の 2 つをします。

1. **予測**。車輪のエンコーダーから分かる速さで、動いた分を x に足します。動いた分にもずれがあるので、p は少し増えます
2. **補正**。測った値 z の方へ、x を寄せます。寄せる割合 k（**カルマンゲイン**）は、p とセンサーのばらつき r で決まります

```text
k = p / (p + r)
x = x + k × (z − x)
p = (1 − k) × p
```

見積もりが不確かなとき（p が大きい）は、k が 1 に近くなり、測った値を強く信じます。見積もりが確かなとき（p が小さい）は、k が 0 に近くなり、測った値を少しだけ信じます。

## やってみよう

### 測った値を見る

ロボットが、壁に近づいたり離れたりしながら、前の距離センサーで壁までの距離を測ります。1 秒に 10 回、20 秒で 200 回測ります。グラフにしてみましょう。

```bash
mkdir -p ~/physical-ai
cd ~/physical-ai
python3 /labs/physical-ai/rangefinder.py plot
```

```text
                               壁までの距離
    ┌──────────────────────────────────────────────────────────────────┐
2.00┤  xx                                                              │
    │xxx                                                               │
    │ x xxx                                                            │
    │.....xxx                     x   x                                │
1.65┤x   ..  x                     x  x x                              │
    │ x    ..xx                   xxxxxx xx x                          │
    │      x..xx                x x......xx xx                         │
    │        .. xx             xx... x   ..x  x                        │
1.29┤         ..xxx          xxx..         .. x                        │
    │           .. x x   x x   ..x          ...xxxx                    │
    │            .. xxxxxxx x..               ...x  x               xx │
    │             ..x xx xx ..                  ...xx x             x..│
0.93┤              x........                   x  ...xx   x        x.. │
    │                   x                           .. x x  x xx xx..  │
    │                                                 ..xx  xx xxx..   │
    │                                                 x ..xx xxxx..x   │
0.58┤                                                     ........     │
    └┬───────────────┬────────────────┬───────────────┬───────────────┬┘
     0               5                10              15             20
                                時間 [秒]
x 測った値　. 本当の距離
そのまま使ったときの誤差（RMSE）: 0.136 m
```

`.` が本当の距離、`x` が測った値です。`x` は線のまわりにばらつき（ノイズ）、しかも線より上に多くあります（かたより）。

**RMSE**（二乗平均平方根誤差）は、ずれの大きさをまとめた数です。1 回ごとのずれを 2 乗して平均し、平方根をとります。小さいほど、本当の値に近いということです。

> [!NOTE]
> 本物のロボットは、本当の距離を知りません。シミュレーターなので、答え合わせができます。

測った値は、CSV でも出せます。

```bash
python3 /labs/physical-ai/rangefinder.py record > run.csv
head -4 run.csv
```

```text
time,distance,reading,speed
0.0,1.707,1.878,-0.009
0.1,1.707,1.650,0.014
0.2,1.707,1.552,0.031
```

列は、時刻（秒）・本当の距離・測った値・速さです。速さは、車輪のエンコーダーから出した「壁までの距離が 1 秒に増える量」です。壁に近づくときは、マイナスになります。速さにも、少しノイズがあります。

### かたよりを測る

壁からちょうど 1.000 m の所にロボットを置き、500 回測ります。平均とばらつきを出してみましょう。

```bash
python3 /labs/physical-ai/rangefinder.py calib > calib.csv
python3 - <<'EOF'
import statistics

values = [float(line) for line in open("calib.csv")]
print(f"回数 {len(values)}")
print(f"平均 {statistics.mean(values):.3f}")
print(f"ばらつき（標準偏差） {statistics.stdev(values):.3f}")
EOF
```

```text
回数 500
平均 1.099
ばらつき（標準偏差） 0.100
```

平均が 1.099 m なので、このセンサーは約 0.10 m 遠めに測ります。これが、かたよりです。ばらつきの大きさを表す**標準偏差**は、0.10 m です。標準偏差を 2 乗した数を**分散**と呼び、カルマンフィルターの r に使います。

### 移動平均

フィルターは、`Filter` というクラスに書きます。シミュレーターは、測るたびに `update(z, speed)` を呼びます。`z` は測った値、`speed` は車輪から出した速さです。`update` は、距離の見積もりを返します。

まず、かたより 0.10 を引いてから、最近の 5 回を平均します。

```bash
cat > ma.py <<'EOF'
from collections import deque

BIAS = 0.10  # 校正で測ったかたより [m]


class Filter:
    def __init__(self):
        self.recent = deque(maxlen=5)  # 最近の 5 回分だけ覚える

    def update(self, z, speed):
        self.recent.append(z - BIAS)
        return sum(self.recent) / len(self.recent)
EOF
python3 /labs/physical-ai/rangefinder.py run ma.py
```

```text
                          フィルターを通した距離
    ┌──────────────────────────────────────────────────────────────────┐
2.00┤  xx                                                              │
    │xxx                                                               │
    │ x xxx                                                            │
    │o.ooooxx                     x   x                                │
1.65┤ooo .oo x                     x  x x                              │
    │ o    ooxx                   xxxxxx xx x                          │
    │      xooox                x xoo.oooxx xx                         │
    │        .ooxx             xx.o  oo oooo  x                        │
1.29┤         .ooxx          xxxooo        ooox                        │
    │           .ooo xx  x x   ooo          .oooxxx                    │
    │            ..oxxxxxxx x.oo              .o.x  x               xx │
    │             .oo oooooooo                  oooxx x             x..│
0.93┤              xooo.oo.o                   x  .ooox   x        x.oo│
    │                o  x                          oooox x  x xx xx.oo │
    │                                                 ooxx  xx xx ..o  │
    │                                                 x oooo xoooooo   │
0.57┤                                                     .oooo.oo     │
    └┬───────────────┬────────────────┬───────────────┬───────────────┬┘
     0               5                10              15             20
                                時間 [秒]
x 測った値　. 本当の距離　o フィルター
誤差（RMSE）: そのまま 0.136 m → フィルター 0.050 m
```

`o` がフィルターの見積もりです。`x` よりも線（`.`）に近くなり、誤差は 0.136 m から 0.050 m に減りました。

### 指数平滑

**指数平滑**は、見積もりを 1 つだけ覚え、測るたびに、測った値の方へ α の割合だけ寄せます。`--no-plot` を付けると、グラフを出さずに誤差だけを出します。

```bash
cat > ema.py <<'EOF'
BIAS = 0.10
ALPHA = 0.3  # 新しく測った値を、どれだけ信じるか（0〜1）


class Filter:
    def __init__(self):
        self.estimate = None

    def update(self, z, speed):
        z = z - BIAS
        if self.estimate is None:
            self.estimate = z
        else:
            self.estimate += ALPHA * (z - self.estimate)
        return self.estimate
EOF
python3 /labs/physical-ai/rangefinder.py run ema.py --no-plot
```

```text
誤差（RMSE）: そのまま 0.136 m → フィルター 0.050 m
```

α を変えると、誤差はどう変わるでしょう。`sed` で `ALPHA` の行だけを書きかえて、4 つ試します。

```bash
for a in 0.1 0.3 0.6 0.9; do
  sed "s/^ALPHA = .*/ALPHA = $a/" ema.py > ema_try.py
  echo "ALPHA = $a"
  python3 /labs/physical-ai/rangefinder.py run ema_try.py --no-plot
done
```

```text
ALPHA = 0.1
誤差（RMSE）: そのまま 0.136 m → フィルター 0.115 m
ALPHA = 0.3
誤差（RMSE）: そのまま 0.136 m → フィルター 0.050 m
ALPHA = 0.6
誤差（RMSE）: そのまま 0.136 m → フィルター 0.060 m
ALPHA = 0.9
誤差（RMSE）: そのまま 0.136 m → フィルター 0.085 m
```

α が小さいと、ゆっくりしか寄せないので、ロボットが動くと見積もりが遅れます。α が大きいと、ノイズまで追いかけてしまいます。ちょうどよい α でも、0.05 m くらいが限りです。

### カルマンフィルター

カルマンフィルターは、動いた分を先に足すので、ロボットが動いていても遅れません。

```bash
cat > kalman.py <<'EOF'
BIAS = 0.10
DT = 0.1  # 測る間かく [秒]
R = 0.10**2  # 距離センサーのばらつき（分散）
Q = (0.05 * DT) ** 2  # 1 回の予測で増える不確かさ。速さのばらつき 0.05 m/s から


class Filter:
    def __init__(self):
        self.x = None  # 距離の見積もり [m]
        self.p = None  # 見積もりの不確かさ（分散）

    def update(self, z, speed):
        z = z - BIAS
        if self.x is None:
            self.x, self.p = z, R
            return self.x
        # 予測: 車輪の速さで、動いた分を足す。不確かさは増える
        self.x += speed * DT
        self.p += Q
        # 補正: 測った値の方へ、k の割合だけ寄せる。不確かさは減る
        k = self.p / (self.p + R)
        self.x += k * (z - self.x)
        self.p *= 1 - k
        return self.x
EOF
python3 /labs/physical-ai/rangefinder.py run kalman.py
```

```text
                          フィルターを通した距離
    ┌──────────────────────────────────────────────────────────────────┐
2.00┤  xx                                                              │
    │xxx                                                               │
    │ x xxx                                                            │
    │o.oooxxx                     x   x                                │
1.65┤ooo oo  x                     x  x x                              │
    │ o    ooxx                   xxxxxx xx x                          │
    │      xooxx                x oooooooox xx                         │
    │        oooxx             xxoo. x   ooo  x                        │
1.29┤         .ooxx          xxoo.         ooox                        │
    │           oo x x   x x  oo.x          .ooxxxx                    │
    │            .ooxxxxxxx oo.               .oox  x               xx │
    │             .oooooooooo.                  oooxx x             xoo│
0.93┤              x........                   x  oo.xx   x        xoo │
    │                   x                          ooo x x  x xx xxoo  │
    │                                                 ooxx  xx xxxoo   │
    │                                                 x oooooxooooox   │
0.58┤                                                     ...o..o.     │
    └┬───────────────┬────────────────┬───────────────┬───────────────┬┘
     0               5                10              15             20
                                時間 [秒]
x 測った値　. 本当の距離　o フィルター
誤差（RMSE）: そのまま 0.136 m → フィルター 0.028 m
```

`o` が `.` にほぼ重なりました。誤差は 0.028 m で、移動平均や指数平滑の半分ほどです。

| やり方 | 誤差（RMSE） |
|---|---|
| そのまま使う | 0.136 m |
| 移動平均（5 回） | 0.050 m |
| 指数平滑（α = 0.3） | 0.050 m |
| カルマンフィルター | 0.028 m |

> [!TIP]
> カルマンフィルターは、ちがう種類のセンサーを組み合わせる、基本の道具です。ここでは、距離センサーと車輪のエンコーダーを組み合わせました。速いけれどずれがたまる IMU と、遅いけれどずれのたまらない GPS を組み合わせるのにも使われます。

## ミッション：ノイズに負けない距離計

別のロボットの距離センサーで、5 回の走りの誤差（RMSE）の平均を、0.04 m より小さくしましょう。このセンサーのかたよりは、まだ分かっていません。

```bash
lab start physical-ai-02
```

`~/missions/physical-ai-02` に、次の 2 つがあります。

- `calib.csv`。壁からちょうど 1.000 m の所で、このセンサーで 500 回測った値です。かたよりは、毎回の `lab start` で変わります
- `filter.py`。`Filter` のひな形です。今は、測った値をそのまま返します

調べたかたよりを `--bias` に付けて `rangefinder.py run` を動かすと、このセンサーに近いもので試せます。できたと思ったら、採点します。採点では、毎回ちがう 5 回の走りを使います。

<!-- doctest: fails -->
```bash
lab check physical-ai-02
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint physical-ai-02` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`calib.csv` の平均から 1.000 を引くと、このセンサーのかたよりになります。「かたよりを測る」と同じ計算です。

</details>

<details markdown="1">
<summary>答えの例</summary>

カルマンフィルターを使います。かたより `BIAS` とばらつき `R` は、`calib.csv` から計算します。`lab reset` でセンサーが変わっても、書き直さずに使えます。

```bash
cd ~/missions/physical-ai-02
cat > filter.py <<'EOF'
import statistics
from pathlib import Path

# 1.000 m の壁を測った値から、かたよりとばらつきを出す
CALIB = [float(v) for v in Path(__file__).with_name("calib.csv").read_text().split()]
BIAS = statistics.mean(CALIB) - 1.000
R = statistics.variance(CALIB)
DT = 0.1
Q = (0.05 * DT) ** 2


class Filter:
    def __init__(self):
        self.x = None
        self.p = None

    def update(self, z, speed):
        z = z - BIAS
        if self.x is None:
            self.x, self.p = z, R
            return self.x
        self.x += speed * DT
        self.p += Q
        k = self.p / (self.p + R)
        self.x += k * (z - self.x)
        self.p *= 1 - k
        return self.x
EOF
lab check physical-ai-02
```

`statistics.variance` は分散（標準偏差の 2 乗）を出す関数です。

</details>

## まとめ

| 言葉 | 意味 |
|---|---|
| LiDAR・カメラ・IMU・エンコーダー・GPS | ロボットのおもなセンサー。得意と苦手がちがうので組み合わせる |
| ノイズ | 測るたびに上下にばらつくずれ。平均すると小さくなる |
| かたより | いつも同じ向きにずれる、決まったずれ。平均しても消えない |
| 校正 | 本当の値が分かっている物を測り、かたよりを調べて引くこと |
| RMSE | ずれを 2 乗して平均し、平方根をとった数。ずれの大きさを表す |
| 移動平均・指数平滑 | 測った値をならす。強くならすほど、動きに遅れる |
| カルマンフィルター | 予測（動いた分を足す）と補正（測った値に寄せる）をくり返す |

[つぎのレッスンへ →](03-pid.md)
