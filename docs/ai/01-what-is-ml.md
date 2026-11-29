# 01 機械学習ってなに

答えの出し方を人が書くのではなく、例から答えの出し方を見つけさせるのが、機械学習です。この回で、次のことができるようになります。

- ルールを書くやり方と、データから学ぶやり方のちがいを説明する
- データ・特徴量・ラベル・モデル・予測という言葉を使い分ける
- k 近傍法を Python で作り、果物の名前を大きさから当てる

## しくみ

### ルールを書くか、データから学ぶか

みかんとレモンを見分けるプログラムを考えます。ふつうのプログラムなら、「幅が高さより大きければ、みかん」のようなルールを人が書きます。果物の種類が増えたり、変わった形のものが混じったりすると、ルールはすぐに追いつかなくなります。

**機械学習（machine learning）**では、答えの付いた例をたくさん見せて、答えの出し方をコンピューターに見つけさせます。

![図: 上の段はふつうのプログラムで、人が書いたルールとデータから答えが出る。下の段は機械学習で、データと答えから学習してモデルを作り、そのモデルが新しいデータの答えを予測する](images/rules-vs-learning.svg)

この教材で使う言葉です。

| 言葉 | 意味 | この回の例 |
|---|---|---|
| **データ** | 学ぶための例の集まり | 大きさを測った果物 30 個 |
| **特徴量（feature）** | 1 つの例を表す数 | 幅と高さ（cm） |
| **ラベル（label）** | 当てたい答え | 果物の名前 |
| **モデル（model）** | データから作った、答えの出し方 | 覚えた 30 個と、多数決のやり方 |
| **学習** | データからモデルを作ること | 30 個を覚える |
| **予測** | モデルで、新しい例の答えを出すこと | 初めて見る果物の名前を当てる |

### 近い k 個の多数決

この回では、いちばん素朴な学び方の **k 近傍法（k-nearest neighbors）**を作ります。やり方は 2 つだけです。

1. 名前を知りたい果物に、大きさが近い順に、覚えた果物を k 個選ぶ
2. その k 個の名前で多数決をする

![図: 幅と高さの平面に、みかん・レモン・りんごの点がまとまって並ぶ。名前の分からない点のまわりの円に入った近い 5 個は、レモン 4 個とりんご 1 個なので、多数決でレモンと予測する](images/knn.svg)

「近さ」は、平面の上の 2 点を結んだ線の長さで測ります。幅の差を a、高さの差を b とすると、近さは次の式で出せます（三平方の定理）。

```text
距離 = √(a² + b²)
```

### 学び方は 3 種類

機械学習には、大きく分けて 3 つの学び方があります。

![図: 教師ありは答えの付いた例から学ぶ。教師なしは答えの無いデータから、似たものの集まりを見つける。強化学習は、試した行動に返ってくる点数（報酬）から、点数が増える行動を覚える](images/three-ways.svg)

| 学び方 | 何から学ぶか | 仕事での例 |
|---|---|---|
| **教師あり学習** | 答え（ラベル）の付いた例 | 迷惑メールの見分け、手書きの数字の読み取り |
| **教師なし学習** | 答えの無いデータ | 買い方の似たお客さんを、グループに分ける |
| **強化学習** | 行動に返ってくる点数（**報酬**） | ゲームの手を覚える、ロボットの歩き方を覚える |

このコースでは、仕事でいちばんよく使う教師あり学習を中心に進めます。

## やってみよう

練習用の Linux で、上から順に打ってみましょう。

### データを見る

果物 30 個の大きさを測ったデータ（作り物）が、`/labs/ai/fruits/train.csv` にあります。

```bash
head -n 6 /labs/ai/fruits/train.csv
```

```text
幅,高さ,果物
6.6,5.5,みかん
8.5,7.0,りんご
6.0,7.7,りんご
6.1,5.9,みかん
8.8,7.0,りんご
```

1 行が 1 個の果物です。幅と高さが特徴量、果物の名前がラベルです。

### 散布図にする

数字の表のままでは、まとまりが見えません。`plotext` という道具で、ターミナルに **散布図**（点を平面に打った図）を描きます。

```bash
mkdir -p ~/ai && cd ~/ai
cat > plot.py <<'EOF'
import csv
import sys

import plotext as plt

MARKS = {"みかん": "o", "レモン": "x", "りんご": "+"}

with open("/labs/ai/fruits/train.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

fig = plt.figure
fig.theme("simple")
fig.plot_size(60, 20)
for name, mark in MARKS.items():
    xs = [float(r["幅"]) for r in rows if r["果物"] == name]
    ys = [float(r["高さ"]) for r in rows if r["果物"] == name]
    fig.draw(fig.signal(xs, ys, marker=mark))
if len(sys.argv) == 3:
    fig.draw(fig.signal([float(sys.argv[1])], [float(sys.argv[2])], marker="?"))
fig.title("o みかん   x レモン   + りんご   ? 調べる果物")
fig.label("幅 (cm)", axis="x")
fig.label("高さ (cm)", axis="y")
fig.show()
EOF
python3 plot.py
```

```text
        o みかん   x レモン   + りんご   ? 調べる果物
   ┌───────────────────────────────────────────────────────┐
8.2┤        x                               +              │
   │x     x                                       +        │
   │      x   x   +                    +          +       o│
   │    x       x                                   +      │
7.2┤          x                                 + +   +    │
   │                                         +             │
   │                                                       │
6.2┤                                                       │
   │               o                                       │
   │                      o                                │
5.2┤                                                       │
   │     o                                                 │
   │        o     oo                                       │
   │              o  o                                     │
4.2┤        o                                              │
   └┬────────┬────────┬────────┬────────┬────────┬────────┬┘
    4.9     5.6      6.3      7.0      7.7      8.4     9.1
高さ (cm)                  幅 (cm)
```

同じ果物が、ひとかたまりに集まっています。よく見ると、おかしな点が 2 つあります。

- りんご（`+`）の群れの右の端に、幅 9.1cm のみかん（`o`）が 1 個
- レモン（`x`）の群れの中に、りんご（`+`）が 1 個

どちらも、データを作った人の **札の付け間違い** です。本物のデータにも、こうした間違いはよく混じっています。

### いちばん近い果物を探す

k 近傍法のプログラムを書きます。`math.dist` が、2 点の距離を計算する関数です。

```bash
cat > knn.py <<'EOF'
import csv
import math
import sys
from collections import Counter


def load(path):
    """CSV を読み、((幅, 高さ), 果物の名前) の並びにする"""
    with open(path, encoding="utf-8") as f:
        return [((float(r["幅"]), float(r["高さ"])), r["果物"]) for r in csv.DictReader(f)]


def nearest(train, x, k):
    """x に近い順に k 個を選ぶ"""
    return sorted(train, key=lambda item: math.dist(item[0], x))[:k]


def predict(train, x, k):
    """近い k 個の名前で多数決をする"""
    votes = Counter(name for _, name in nearest(train, x, k))
    return votes.most_common(1)[0][0]


if __name__ == "__main__":
    train = load("/labs/ai/fruits/train.csv")
    x = (float(sys.argv[1]), float(sys.argv[2]))
    k = int(sys.argv[3])
    for size, name in nearest(train, x, k):
        print(f"{name}  {size}  距離 {math.dist(size, x):.2f}")
    print("予測:", predict(train, x, k))
EOF
python3 knn.py 6.3 5.0 1
```

```text
みかん  (6.1, 4.9)  距離 0.22
予測: みかん
```

幅 6.3cm・高さ 5.0cm の果物に、いちばん近いのはみかんでした。`k` を 1 にしたので、その 1 個の名前が、そのまま予測になります。

### 付け間違いにだまされる

次は、幅 6.1cm・高さ 7.6cm の果物です。

```bash
python3 knn.py 6.1 7.6 1
```

```text
りんご  (6.0, 7.7)  距離 0.14
予測: りんご
```

りんごと予測しました。散布図に `?` で出して、場所を確かめます。

```bash
python3 plot.py 6.1 7.6
```

```text
        o みかん   x レモン   + りんご   ? 調べる果物
   ┌───────────────────────────────────────────────────────┐
8.2┤        x                               +              │
   │x     x                                       +        │
   │      x   x   +?                   +          +       o│
   │    x       x                                   +      │
7.2┤          x                                 + +   +    │
   │                                         +             │
   │                                                       │
6.2┤                                                       │
   │               o                                       │
   │                      o                                │
5.2┤                                                       │
   │     o                                                 │
   │        o     oo                                       │
   │              o  o                                     │
4.2┤        o                                              │
   └┬────────┬────────┬────────┬────────┬────────┬────────┬┘
    4.9     5.6      6.3      7.0      7.7      8.4     9.1
高さ (cm)                  幅 (cm)
```

`?` はレモンの群れの中にあります。すぐ隣の `+` が、札を付け間違えた点です。1 個だけを見ると、その間違いをそのまま答えてしまいます。

### 多数決にする

近い 5 個で多数決をします。

```bash
python3 knn.py 6.1 7.6 5
```

```text
りんご  (6.0, 7.7)  距離 0.14
レモン  (5.8, 7.4)  距離 0.36
レモン  (5.7, 7.7)  距離 0.41
レモン  (5.7, 7.1)  距離 0.64
レモン  (5.4, 7.7)  距離 0.71
予測: レモン
```

近い 5 個のうち 4 個がレモンなので、レモンと予測しました。間違いが 1 個混じっていても、多数決なら負けません。

### 何個当たるか数える

本当に良くなったかは、答えを知っている別の果物で確かめます。`/labs/ai/fruits/test.csv` には、名前の分かっている果物が 15 個あります。学習には使わず、試験のためだけに取っておいたデータです。

```bash
cat > score.py <<'EOF'
from knn import load, predict

train = load("/labs/ai/fruits/train.csv")
test = load("/labs/ai/fruits/test.csv")
for k in (1, 3, 5, 15, 30):
    hits = sum(predict(train, x, k) == name for x, name in test)
    print(f"k = {k:2d}  当たり {hits}/{len(test)}")
EOF
python3 score.py
```

```text
k =  1  当たり 13/15
k =  3  当たり 15/15
k =  5  当たり 15/15
k = 15  当たり 15/15
k = 30  当たり 5/15
```

当たった数を全体の数で割った値を **正解率** と呼びます。k が 5 なら 15 ÷ 15 で 100%、k が 1 なら 13 ÷ 15 で 87% です。

k が 1 のときは、付け間違いにだまされて 2 個を外しました。k が 30 のときは、30 個すべての多数決なので、いちばん数の多いみかんばかりを答えてしまいます。k は、学習の前に人が決める設定です。小さすぎても大きすぎても、うまく当たりません。

> [!NOTE]
> 果物の名前を当てるように、答えがいくつかの種類のどれかになる問題を **分類**、値段や時間のように答えが数になる問題を **回帰** と呼びます。次の回では回帰を扱います。

## ミッション：未知の果物を当てろ

八百屋さんに、名前の札が取れた果物が届きました。キウイも増えて、4 種類です。お店の人が測った 160 個のデータ（`train.csv`）には、札の付け間違いが混じっています。

下書きの `fruit.py` の `predict` は、いちばん近い 1 個の名前を答えるだけです。近い何個かの多数決にして、初めて見る果物の正解率を 90% 以上にしましょう。`lab check` は、採点のたびにちがう果物を 2000 個作って、あなたの `predict` に当てさせます。

```bash
lab start ai-01
```

作業場所に入って、下書きのまま試してみます。

```bash
cd ~/missions/ai-01
python3 fruit.py
```

```text
sample.csv で試すと 84/100 個が当たり（目標は 90% 以上）
```

練習用の `sample.csv` では、84% しか当たりません。`predict` を直したら、採点します。

<!-- doctest: fails -->
```bash
lab check ai-01
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint ai-01` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`python3 fruit.py` で、今の当たりの数が出ます。`train.csv` には札の付け間違いが混じっているので、いちばん近い 1 個だけを見ると、その間違いをそのまま答えてしまいます。

</details>

<details markdown="1">
<summary>答えの例</summary>

近い 5 個の名前を `Counter` で数え、いちばん多い名前を答えます。

```bash
cd ~/missions/ai-01
cat > fruit.py <<'EOF'
"""名前の札が取れた果物を、大きさ（幅と高さ）から当てる。"""

import csv
import math
from collections import Counter


def load(path):
    """CSV を読み、((幅, 高さ), 果物の名前) の並びにする。"""
    with open(path, encoding="utf-8") as f:
        return [((float(r["幅"]), float(r["高さ"])), r["果物"]) for r in csv.DictReader(f)]


def predict(train, x, k=5):
    """大きさ x = (幅, 高さ) の果物の名前を、近い k 個の多数決で当てる。"""
    nearest = sorted(train, key=lambda item: math.dist(item[0], x))[:k]
    votes = Counter(name for _, name in nearest)
    return votes.most_common(1)[0][0]


if __name__ == "__main__":
    train = load("train.csv")
    sample = load("sample.csv")
    hits = sum(predict(train, x) == name for x, name in sample)
    print(f"sample.csv で試すと {hits}/{len(sample)} 個が当たり（目標は 90% 以上）")
EOF
python3 fruit.py
lab check ai-01
```

</details>

## まとめ

| 言葉・道具 | 意味 |
|---|---|
| 機械学習 | 答えの付いた例から、答えの出し方（モデル）を見つけさせる |
| 特徴量・ラベル | 例を表す数・当てたい答え |
| 学習・予測 | データからモデルを作る・モデルで新しい例の答えを出す |
| 教師あり・教師なし・強化学習 | 答えの付いた例・答えの無いデータ・報酬から学ぶ |
| k 近傍法 | 近い k 個の多数決で答える |
| 試験用のデータ | 学習に使わず、当たるかを確かめるために取っておくデータ |
| `plotext` | ターミナルにグラフを描く Python の道具 |

[つぎのレッスンへ →](02-gradient-descent.md)
