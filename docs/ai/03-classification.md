# 03 分類と評価

手書きの数字の画像を読み分けるモデルを作り、その実力を正しく測ります。この回で、次のことができるようになります。

- データを訓練用と試験用に分けて、初めて見るデータでの実力を測る
- 決定木の深さを変えて、過学習を見つける
- 混同行列・適合率・再現率で、どこを間違えているかを調べる

## しくみ

### 訓練用と試験用に分ける

学習に使ったデータで採点すると、答えを丸暗記しただけのモデルでも満点になってしまいます。そこで、データの一部を学習に使わずに取っておき、採点にだけ使います。

```mermaid
flowchart LR
  A["全部の画像<br>1797 枚"] --> B["訓練データ<br>1347 枚"]
  A --> C["試験データ<br>450 枚"]
  B --> D["学習"] --> E["モデル"]
  C --> F["採点<br>（正解率）"]
  E --> F
```

学習に使う分を **訓練データ**、採点のために取っておく分を **試験データ（テストデータ）** と呼びます。試験データは、本番でモデルが出会う「初めて見るデータ」の代わりです。

### 決定木は、質問をくり返す木

この回では、**決定木（decision tree）** というモデルを使います。決定木は、「この点のインクは薄いか」のような、はい・いいえで答えられる質問をくり返して、答えにたどり着きます。

![図: 左は 8×8 の数字の画像で、真ん中の点 36、その上の点 28、右上の点 21 に印がある。右は深さ 2 の決定木で、点 36 のインクが無ければ、点 28 のインクが薄いと 0、濃いと 9。点 36 にインクがあれば、点 21 のインクが無いと 6、あると 7 と答える](images/decision-tree.svg)

質問を重ねる回数を、木の **深さ** と呼びます。深さ 2 の木は、答えを 4 種類までしか出せません。深くするほど、細かく分けられます。

### 深くしすぎると、過学習する

木を深くすると、訓練データの正解率はどんどん上がり、やがて 100% になります。ところが、試験データの正解率は、途中で伸びなくなります。

![図: 横が決定木の深さ、縦が正解率のグラフ。訓練データの正解率は深さ 14 で 100% まで上がる。試験データの正解率は深さ 9 からほぼ 86% のまま止まり、2 本の線の差が開いていく。この差が過学習](images/overfitting.svg)

訓練データに合わせすぎて、初めて見るデータで実力が出ない状態を、**過学習（overfitting）** と呼びます。過学習は、訓練データと試験データの正解率の差で見つけます。

### 間違い方を調べる

正解率は、全部まとめた 1 つの数です。どの数字をどう間違えたかは、**混同行列（confusion matrix）** で調べます。本当の答えを行、予測を列にとり、組ごとの枚数を数えた表です。

1 つの数字、たとえば 8 に注目すると、間違いには 2 つの向きがあります。

![図: 8 かどうかで見た、決定木の試験の結果。本当に 8 の 43 枚のうち 37 枚を 8 と当て、6 枚を見のがした。8 ではない 407 枚のうち 11 枚を 8 とまちがえた。適合率は 37 ÷ 48 で 0.77、再現率は 37 ÷ 43 で 0.86](images/precision-recall.svg)

| 言葉 | 意味 | 低いと困ること（迷惑メールの見分けなら） |
|---|---|---|
| **適合率（precision）** | 「8」と予測したもののうち、本当に 8 だった割合 | ふつうのメールを、迷惑メールとして捨ててしまう |
| **再現率（recall）** | 本当の 8 のうち、「8」と予測できた割合 | 迷惑メールが、すり抜けて届いてしまう |

どちらを重く見るかは、使い道で決まります。

## やってみよう

### 手書きの数字を見る

scikit-learn（Python の機械学習の道具）には、手書きの数字の画像が 1797 枚入っています。`/labs/ai/digits/show.py` で、何枚か文字の絵にして見てみます。

```bash
python3 /labs/ai/digits/show.py 0 1 2 3
```

```text
0 番（答え 0）       1 番（答え 1）       2 番（答え 2）       3 番（答え 3）
|    --##++..    |   |      ####--    |   |      ::%%##    |   |    ==%%##..    |
|    ##%%**%%--  |   |      **@@++    |   |    ::@@%%%%    |   |  ==##--%%::    |
|  ::%%..  **==  |   |    ::%%@@--    |   |    ==##==@@    |   |  ....####      |
|  ::##    ====  |   |  ==%%@@@@..    |   |    ..--%%**    |   |    ..%%**..    |
|  --==    ++==  |   |    ..@@@@::    |   |  ..==##%%..    |   |      ..####..  |
|  ::**  ..##==  |   |    ..@@@@--    |   |  ++@@@@--      |   |        ..**==  |
|  ..%%--**##    |   |    ..@@@@--    |   |  ::##@@@@**--  |   |    ==::--%%++  |
|    --##**      |   |      **@@**    |   |      ::**@@++  |   |    ==####++    |
```

1 枚は 8×8 の 64 個の点で、点ごとにインクの濃さ（0〜16）が入っています。モデルにとっての特徴量は、この 64 個の数です。

### 訓練用と試験用に分ける

分け方のプログラムを、まず 1 つ作ります。ほかのプログラムは、ここから読み込みます。

```bash
mkdir -p ~/ai && cd ~/ai
cat > split.py <<'EOF'
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0, stratify=y
)

if __name__ == "__main__":
    print("全部:", X.shape)
    print("訓練:", X_train.shape, " 試験:", X_test.shape)
EOF
python3 split.py
```

```text
全部: (1797, 64)
訓練: (1347, 64)  試験: (450, 64)
```

`X` は画像（1 行が 1 枚の 64 個の数）、`y` は答えの数字です。`train_test_split` が、25% を試験用に取り分けます。`random_state=0` は乱数の種で、何度打っても同じ分け方になります。`stratify=y` は、どの数字も同じ割合で両方に入るようにする指定です。

### 決定木の質問を読む

深さ 2 の決定木を学習させて、どんな質問を覚えたかを出します。

```bash
cat > questions.py <<'EOF'
from sklearn.tree import DecisionTreeClassifier, export_text

from split import X_train, y_train

model = DecisionTreeClassifier(max_depth=2, random_state=0)
model.fit(X_train, y_train)
print(export_text(model, feature_names=[f"点{i}" for i in range(64)]))
EOF
python3 questions.py
```

```text
|--- 点36 <= 0.50
|   |--- 点28 <= 4.50
|   |   |--- class: 0
|   |--- 点28 >  4.50
|   |   |--- class: 9
|--- 点36 >  0.50
|   |--- 点21 <= 0.50
|   |   |--- class: 6
|   |--- 点21 >  0.50
|   |   |--- class: 7
```

`model.fit` が学習です。「点36 <= 0.50」は、真ん中の点 36 のインクの濃さが 0.5 以下（ほぼ白）か、という質問です。0 の字は真ん中が空いているので、この質問で 0 を見分けられます。上の図と同じ木です。

### 深さを変えて、過学習を見る

深さを変えながら、訓練データと試験データの正解率を並べます。`model.score` が、正解率を出す関数です。

```bash
cat > tree.py <<'EOF'
from sklearn.tree import DecisionTreeClassifier

from split import X_test, X_train, y_test, y_train

for depth in (1, 2, 4, 6, 8, 10, 12, 14):
    model = DecisionTreeClassifier(max_depth=depth, random_state=0)
    model.fit(X_train, y_train)
    train = model.score(X_train, y_train)
    test = model.score(X_test, y_test)
    print(f"深さ {depth:2d}  訓練 {train:.3f}  試験 {test:.3f}  差 {train - test:.3f}")
EOF
python3 tree.py
```

```text
深さ  1  訓練 0.198  試験 0.198  差 0.000
深さ  2  訓練 0.318  試験 0.320  差 -0.002
深さ  4  訓練 0.595  試験 0.576  差 0.019
深さ  6  訓練 0.817  試験 0.764  差 0.052
深さ  8  訓練 0.933  試験 0.831  差 0.102
深さ 10  訓練 0.984  試験 0.858  差 0.126
深さ 12  訓練 0.995  試験 0.853  差 0.141
深さ 14  訓練 1.000  試験 0.856  差 0.144
```

深さ 14 では、訓練データを全部当てています。それでも、試験データは 86% ほどしか当たりません。深さ 10 より先は、訓練データを覚えるだけで、試験の正解率はもう上がりません。

### 間違い方を調べる

深さ 10 の木の、試験データでの混同行列と、数字ごとの適合率・再現率を出します。

```bash
cat > report.py <<'EOF'
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.tree import DecisionTreeClassifier

from split import X_test, X_train, y_test, y_train

model = DecisionTreeClassifier(max_depth=10, random_state=0)
model.fit(X_train, y_train)
predicted = model.predict(X_test)
print(confusion_matrix(y_test, predicted))
print(classification_report(y_test, predicted, digits=3))
EOF
python3 report.py
```

```text
[[42  0  0  0  1  0  0  0  1  1]
 [ 0 38  2  2  2  0  0  1  1  0]
 [ 0  0 37  3  0  0  2  1  1  0]
 [ 0  1  1 38  1  0  0  0  5  0]
 [ 1  0  1  0 37  1  0  2  1  2]
 [ 0  1  2  2  0 40  0  0  1  0]
 [ 0  1  0  0  2  0 41  1  0  0]
 [ 0  0  1  0  0  1  0 41  1  1]
 [ 0  2  2  1  0  1  0  0 37  0]
 [ 0  1  1  3  0  3  0  2  0 35]]
              precision    recall  f1-score   support

           0      0.977     0.933     0.955        45
           1      0.864     0.826     0.844        46
           2      0.787     0.841     0.813        44
           3      0.776     0.826     0.800        46
           4      0.860     0.822     0.841        45
           5      0.870     0.870     0.870        46
           6      0.953     0.911     0.932        45
           7      0.854     0.911     0.882        45
           8      0.771     0.860     0.813        43
           9      0.897     0.778     0.833        45

    accuracy                          0.858       450
   macro avg      0.861     0.858     0.858       450
weighted avg      0.861     0.858     0.858       450
```

上の表が混同行列です。行が本当の数字（0〜9）、列が予測です。たとえば 4 行め（本当は 3）の 9 列め（予測は 8）にある 5 は、3 を 8 と間違えた枚数です。斜めに並んだ数が、当たった枚数です。

下の表は、数字ごとの成績です。

| 列 | 意味 |
|---|---|
| `precision` | 適合率 |
| `recall` | 再現率 |
| `f1-score` | **F1**。適合率と再現率をまとめた数で、両方が高いときだけ高くなる |
| `support` | 試験データにあった枚数 |

8 の行を見ると、適合率 0.771・再現率 0.860 です。上の図の数と同じです。

### ほかのモデルに取りかえる

scikit-learn のモデルは、どれも `fit`（学習）・`predict`（予測）・`score`（正解率）の同じ使い方です。01 の回で作った k 近傍法も、`KNeighborsClassifier` として入っています。1 行を取りかえるだけで、試せます。

```bash
cat > knn.py <<'EOF'
from sklearn.neighbors import KNeighborsClassifier

from split import X_test, X_train, y_test, y_train

model = KNeighborsClassifier(n_neighbors=3)
model.fit(X_train, y_train)
print(f"訓練 {model.score(X_train, y_train):.3f}  試験 {model.score(X_test, y_test):.3f}")
EOF
python3 knn.py
```

```text
訓練 0.991  試験 0.987
```

同じ試験データで、決定木の 86% から 98.7% に上がりました。データに合うモデルを選ぶことも、機械学習の大事な仕事です。

## ミッション：手書き数字を当てろ

郵便番号を読む機械に、新しいモデルを入れることになりました。手書きの数字の画像 `train.npz` で学習したモデルを `model.pkl` に保存してください。採点では、あなたが見たことのない、残しておいた試験用の画像を読ませます。正解率 95% 以上なら合格です。

画像の分け方は、ミッションを始めるたびに変わります。

```bash
lab start ai-03
```

作業場所には、下書きの `train.py` があります。決定木で学習して、`model.pkl` に保存するプログラムです。まず、そのまま動かします。

```bash
cd ~/missions/ai-03
python3 train.py
```

```text
正解率: 1.000
```

正解率 1.000、つまり 100% と出ました。本当でしょうか。採点してみます。

<!-- doctest: fails -->
```bash
lab check ai-03
```

`lab check` は、数字ごとの再現率の表と、試験用の画像での正解率を出します。`train.py` が出した 100% との差は、この回で学んだ過学習です。モデルを取りかえて、学習に使っていない画像で実力を確かめながら、95% を目指しましょう。

<details markdown="1">
<summary>ヒント</summary>

`lab hint ai-03` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`train.py` が出す正解率は、学習に使った画像で測ったものです。初めて見る画像での実力は、学習に使っていない画像で測りましょう。

</details>

<details markdown="1">
<summary>答えの例</summary>

`train.npz` の 25% を取っておき、k 近傍法の実力をそこで確かめます。確かめたら、全部の画像で学習し直して保存します。

```bash
cd ~/missions/ai-03
cat > train.py <<'EOF'
"""手書きの数字を読むモデルを作り、model.pkl に保存する。"""

import pickle

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

data = np.load("train.npz")
X, y = data["X"], data["y"]

X_fit, X_val, y_fit, y_val = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
model = KNeighborsClassifier(n_neighbors=3)
model.fit(X_fit, y_fit)
print(f"取っておいた画像での正解率: {model.score(X_val, y_val):.3f}")

model.fit(X, y)
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
EOF
python3 train.py
lab check ai-03
```

`pickle` は、Python のものをファイルに保存する道具です。学習したモデルをそのまま保存でき、`pickle.load` で読み戻せます。

</details>

## まとめ

| 言葉 | 意味 |
|---|---|
| 訓練データ・試験データ | 学習に使う分・採点のために取っておく分 |
| 決定木・深さ | 質問をくり返して答える木・質問を重ねる回数 |
| 過学習 | 訓練データに合わせすぎて、初めて見るデータで実力が出ないこと |
| 混同行列 | 本当の答えと予測の組ごとに、数を数えた表 |
| 適合率・再現率 | 予測したもののうち当たった割合・本物のうち見つけた割合 |
| F1 | 適合率と再現率をまとめた数 |
| `fit`・`predict`・`score` | scikit-learn のモデルの、学習・予測・正解率 |

[つぎのレッスンへ →](04-neural-network.md)
