# ボス戦：迷惑メッセージを見分けろ

## 何が起きているか

あなたの会社の社内チャットに、迷惑メッセージが紛れ込むようになりました。「当選しました」「アカウントが停止されました」……。ふつうの連絡と同じ画面に届くので、うっかりリンクを開いてしまう人が出ています。

情報システム部から、迷惑メッセージを見分ける **フィルター** を作ってほしいと頼まれました。手元には、これまでに届いた 600 通と、迷惑かどうかの印があります。ただし、送り主は文面を少しずつ変えてきます。学習に使ったメッセージには無い「新しい手口」も、見分けなければなりません。

> [!NOTE]
> メッセージは、この教材のために作った作り物です。人の名前・サービス・URL は、実在のものとは関係ありません。

## 作戦

このコースで覚えたことを、つなげて使います。

```mermaid
flowchart LR
  A["train.csv<br>印の付いた 600 通"] --> B["文字の組を数えて<br>数の並びにする"]
  B --> C["モデルで学習"]
  C --> D["model.pkl"]
  E["新しいメッセージ"] --> F["filter.py"]
  D --> F
  F --> G["1 行に 1 つ<br>迷惑なら 1・ふつうなら 0"]
  G --> H["lab check<br>F1 を測る"]
```

| すること | 使うもの | 学んだ回 |
|---|---|---|
| 文を数の並びにする | `CountVectorizer(analyzer="char")` | 05 |
| 学習する・取っておいたデータで確かめる | `fit`・`train_test_split`・F1 | 01・03 |
| モデルを保存して、読み戻す | `pickle` | 03 |
| 1 通ずつ読んで答える | `sys.stdin`（下で説明） | — |

`lab check` は、あなたが見たことのない 400 通を `filter.py` に読ませて、**F1** を測ります。そのうち 3 割は、新しい手口の文面です。F1 は、適合率（迷惑と判定したもののうち、本当に迷惑だった割合）と、再現率（本当の迷惑のうち、見つけた割合）をまとめた数です。ふつうの連絡を迷惑と判定して捨てても、迷惑を見のがしても、F1 は下がります。F1 が 0.90 以上なら勝ちです。

## ミッション：迷惑メッセージを見分けろ

```bash
lab start ai-boss
```

メッセージは、ミッションを始めるたびに作り直されます。作業場所には、2 つのファイルがあります。

```bash
cd ~/missions/ai-boss
wc -l train.csv inbox.txt
```

```text
  601 train.csv
    8 inbox.txt
  609 total
```

`train.csv` は、学習用の 600 通です（1 行めは見出し）。列 `迷惑` が、迷惑なら 1、ふつうなら 0 の印です。`inbox.txt` は、新しく届いた 8 通で、印はありません。中身を見てみましょう。

```bash
head -n 4 train.csv
cat inbox.txt
```

作るのは、次の 2 つのプログラムです。

| ファイル | すること |
|---|---|
| `train.py` | `train.csv` で学習して、モデルを `model.pkl` に保存する |
| `filter.py` | **標準入力** から 1 行に 1 通ずつメッセージを読み、1 行に 1 つ、迷惑なら `1`、ふつうなら `0` を出す |

標準入力は、プログラムが読む入り口です。`python3 filter.py < inbox.txt` のように `<` を使うと、ファイルの中身を流し込めます。Python では、`for line in sys.stdin:` で 1 行ずつ読めます。`lab check` も、同じやり方で 400 通を流し込みます。

できたら、採点します。

<!-- doctest: fails -->
```bash
lab check ai-boss
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint ai-boss` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

05 の回の `CountVectorizer(analyzer="char", ngram_range=(1, 3))` で文を数の並びにし、03 の回のように `fit` します。`make_pipeline` で、数え方とモデルを 1 つにまとめると、保存が楽です。

</details>

<details markdown="1">
<summary>答えの例</summary>

1〜3 文字の組を数える `CountVectorizer` と、k 近傍法を、`make_pipeline` で 1 つのモデルにまとめます。まとめたモデルは、文のまま `fit` と `predict` に渡せます。

```bash
cd ~/missions/ai-boss
cat > train.py <<'EOF'
import csv
import pickle

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline

with open("train.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
texts = [r["本文"] for r in rows]
labels = [int(r["迷惑"]) for r in rows]

model = make_pipeline(
    CountVectorizer(analyzer="char", ngram_range=(1, 3)),
    KNeighborsClassifier(n_neighbors=3),
)
X_fit, X_val, y_fit, y_val = train_test_split(
    texts, labels, test_size=0.25, random_state=0, stratify=labels
)
model.fit(X_fit, y_fit)
print(f"取っておいたメッセージでの F1: {f1_score(y_val, model.predict(X_val)):.3f}")

model.fit(texts, labels)
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
EOF
cat > filter.py <<'EOF'
import pickle
import sys

with open("model.pkl", "rb") as f:
    model = pickle.load(f)
messages = [line.rstrip("\n") for line in sys.stdin]
for label in model.predict(messages):
    print(label)
EOF
python3 train.py
python3 filter.py < inbox.txt
lab check ai-boss
```

取っておいたメッセージでの F1 より、`lab check` の F1 のほうが低くなることがあります。新しい手口は、学習に使ったメッセージに無い文面だからです。本番で届くデータが、学習に使ったデータと同じとは限りません。仕事で機械学習を使うときに、いつも気を付けることです。

決定木に取りかえると、新しい手口を見のがして、F1 が 0.9 に届かないことがあります。比べてみましょう。

</details>

## 勝ったら

機械学習・AI のコースは、これで全部です。データから学ぶしくみ、誤差を小さくする学習、実力の正しい測り方、ニューラルネットワーク、LLM の部品を、手を動かして確かめました。

[ニューラルネットの遊び場](playground.md) では、ブラウザの中で小さなニューラルネットワークが学習する様子を、触りながら見られます。
