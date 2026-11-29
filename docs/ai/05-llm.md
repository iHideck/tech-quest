# 05 LLM のしくみ

チャットで質問に答える AI の多くは、**LLM（大規模言語モデル、large language model）** を使っています。LLM は、「次に来る言葉」を当てることを、何度もくり返して文を書きます。この回では、その部品を小さく作って動かします。この回で、次のことができるようになります。

- 文をトークンに切る、BPE のやり方を説明する
- 埋め込みとコサイン類似度で、言葉や文の近さを数にする
- 次の文字の確率から文を作り、温度で選び方を変える

## しくみ

### 次の言葉を当てて、つなげる

LLM がしていることは、1 つの流れのくり返しです。

![図: 「注文の多い料理」という文を、トークンに切り、埋め込み（数の並び）にし、注意とニューラルネットワークの層を何段も通して、次のトークンごとの点数を出す。点数をソフトマックスで確率にし、1 つ選んで文の後ろにつなげ、また最初に戻る](images/llm-pipeline.svg)

| 部品 | すること |
|---|---|
| **トークン（token）** | 文を切った、ひとかけら。1 文字のことも、よく出る文字の組のこともある |
| **埋め込み（embedding）** | トークンを、意味を表す数の並び（ベクトル）にしたもの |
| **注意（attention）** | 前の言葉のどれに注目するかを決めて、意味を混ぜ合わせるしくみ |
| ニューラルネットワーク | 04 の回で作ったもの。LLM では、とても大きなものを何段も重ねる |
| **ソフトマックス（softmax）** | 次のトークンごとの点数を、合計 1 の確率にする |

### トークンと BPE

コンピューターは、文をそのまま扱えません。まず文をトークンに切り、トークンごとに番号を付けます。切り方でよく使われるのが **BPE（Byte Pair Encoding）** です。

1. 文を、1 文字ずつのトークンに切る
2. 隣り合う 2 つのトークンの組を数え、いちばん多い組を 1 つのトークンにくっつける
3. 2 をくり返す

よく出る「ました。」のような組が 1 つのトークンになり、同じ文を少ないトークンで表せるようになります。

### 埋め込みとコサイン類似度

埋め込みは、トークンを数の並びにしたものです。意味の近い言葉ほど、数の並びの「向き」が近くなるように、データから学びます。向きの近さは **コサイン類似度** で測ります。

![図: 「動物らしさ」と「食べ物らしさ」の 2 つの数で、言葉を矢印にした図。犬と山猫の矢印は向きが近く、コサイン類似度は 0.97。犬と団子の矢印は向きが離れていて、0.22。団子とクリームは 0.99](images/embedding.svg)

```text
コサイン類似度 = (a₁×b₁ + a₂×b₂ + …) ÷ (a の長さ × b の長さ)
```

2 本の矢印の間の角の、コサイン（cos）です。同じ向きなら 1、直角なら 0、反対向きなら −1 になります。

### 温度と top-k

次のトークンは、確率に従って選びます。そのとき、確率の分かれ具合を変えるのが **温度（temperature）** です。点数を温度で割ってから、ソフトマックスで確率にします。

```text
確率ᵢ = exp(点数ᵢ ÷ 温度) ÷ (exp(点数₁ ÷ 温度) + exp(点数₂ ÷ 温度) + …)
```

![図: 「料理」の次の文字の確率を、温度ごとに並べた棒グラフ。温度 0.5 では「店」が 0.70 と強くなり、温度 1 では 0.44、温度 2 では 0.31 と、ほかの候補との差が小さくなる](images/temperature.svg)

| 温度 | 選び方 |
|---|---|
| 低い（0.2 など） | 確率の高い候補ばかり選ぶ。同じ言葉のくり返しにはまりやすい |
| 1 | 学んだ確率のまま選ぶ |
| 高い（2 など） | 確率の低い候補も選ぶ。文の幅は広がるが、つながりのおかしな文も増える |

**top-k** は、点数の高い k 個だけを候補に残し、ほかは選ばないようにするやり方です。温度を上げても、ありえない候補を選ばずにすみます。

### 注意（attention）

この回で作るモデルは、前の 2 文字だけを見て次の文字を当てます。それでは、少し前に出てきた言葉の意味を使えません。LLM は、注意というしくみで、前にある言葉の全部を見て、どれにどれだけ注目するかを決めます。

![図: 「紳士は戸を見つけた。それには字が書いてあった。」の「それ」が、前の言葉のどれに注目するかを、線の太さで表す。「戸」への線がいちばん太く、「紳士」は細い。前の 2 文字だけを見るモデルには、「戸」は見えない](images/attention.svg)

注目の度合いも、学習で決まる重みから計算します。LLM は、注意とニューラルネットワークの層を何十段も重ね、とても多くの文で「次の言葉を当てる」学習をしたものです。この形のモデルを **Transformer** と呼びます。

## やってみよう

### 文章を読む

宮沢賢治の「注文の多い料理店」を使います。[青空文庫](https://www.aozora.gr.jp/cards/000081/card43754.html)で公開されている、著作権の保護期間が終わった作品です。ルビ（ふりがな）は外してあります。出典は `/labs/ai/text/README.md` にもまとめてあります。

```bash
head -n 2 /labs/ai/text/chumon.txt
```

```text
　二人の若い紳士が、すっかりイギリスの兵隊のかたちをして、ぴかぴかする鉄砲をかついで、白熊のような犬を二疋つれて、だいぶ山奥の、木の葉のかさかさしたとこを、こんなことを云いながら、あるいておりました。
「ぜんたい、ここらの山は怪しからんね。鳥も獣も一疋も居やがらん。なんでも構わないから、早くタンタアーンと、やって見たいもんだなあ。」
```

### BPE でトークンを作る

1 文字ずつのトークンから始めて、いちばん多い組を 10 回くっつけます。

```bash
mkdir -p ~/ai && cd ~/ai
cat > bpe.py <<'EOF'
from collections import Counter
from pathlib import Path

lines = Path("/labs/ai/text/chumon.txt").read_text(encoding="utf-8").splitlines()
text = "".join(line.strip() for line in lines)
tokens = list(text)
print(f"文字の数 {len(text)}、文字の種類 {len(set(text))}")
for step in range(1, 11):
    pairs = Counter(zip(tokens, tokens[1:]))
    (a, b), count = pairs.most_common(1)[0]
    merged = []
    i = 0
    while i < len(tokens):
        if tokens[i : i + 2] == [a, b]:
            merged.append(a + b)
            i += 2
        else:
            merged.append(tokens[i])
            i += 1
    tokens = merged
    print(f"{step:2d} 回目  [{a}] + [{b}] → [{a + b}]（{count} 回）  トークンの数 {len(tokens)}")
print("|".join(tokens[-20:]))
EOF
python3 bpe.py
```

```text
文字の数 5400、文字の種類 425
 1 回目  [し] + [た] → [した]（84 回）  トークンの数 5316
 2 回目  [した] + [。] → [した。]（71 回）  トークンの数 5245
 3 回目  [。] + [」] → [。」]（62 回）  トークンの数 5183
 4 回目  [ま] + [した。] → [ました。]（61 回）  トークンの数 5122
 5 回目  [っ] + [て] → [って]（47 回）  トークンの数 5075
 6 回目  [し] + [て] → [して]（33 回）  トークンの数 5042
 7 回目  [い] + [て] → [いて]（33 回）  トークンの数 5009
 8 回目  [。」] + [「] → [。」「]（32 回）  トークンの数 4977
 9 回目  [ど] + [う] → [どう]（28 回）  トークンの数 4949
10 回目  [り] + [ました。] → [りました。]（27 回）  トークンの数 4922
って|も|、|も|う|も|と|の|と|お|り|に|な|お|り|ま|せ|ん|で|した。
```

「し」と「た」がくっつき、次に「した」と「。」が、そのあと「ま」と「した。」がくっついて、「ました。」が 1 つのトークンになりました。くっつけるたびに、トークンの数が減っていきます。最後の行は、本文の終わりを、できたトークンで切ったものです（`|` が切れ目）。「って」や「した。」が、1 つのトークンになっています。

本物の LLM は、とても多くの文で、くっつける回数を何万回にもして、トークンを作ります。

### 埋め込みとコサイン類似度

言葉を、2 つの数（動物らしさ、食べ物らしさ）の並びにして、近さを比べます。数は、説明のために手で決めたものです。本物の LLM は、もっとずっと長い数の並びを、データから学びます。

```bash
cat > embed.py <<'EOF'
import numpy as np


def cosine(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


words = {
    "犬": np.array([0.9, 0.1]),
    "山猫": np.array([0.8, 0.3]),
    "団子": np.array([0.1, 0.9]),
    "クリーム": np.array([0.2, 0.8]),
}
for a, b in [("犬", "山猫"), ("団子", "クリーム"), ("犬", "団子")]:
    print(f"{a} と {b}: {cosine(words[a], words[b]):.2f}")
EOF
python3 embed.py
```

```text
犬 と 山猫: 0.97
団子 と クリーム: 0.99
犬 と 団子: 0.22
```

`np.dot` は掛けて足す計算、`np.linalg.norm` は矢印の長さです。動物どうし、食べ物どうしは 1 に近く、動物と食べ物は 0 に近くなりました。

### 文を数の並びにする

文の近さも、同じように測れます。いちばん素朴なやり方は、文に出てくる 2 文字の組を数えて、数の並びにすることです。scikit-learn の `CountVectorizer` が数えてくれます。

```bash
cat > sentences.py <<'EOF'
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

sentences = [
    "注文はずいぶん多いでしょうがどうか一々こらえて下さい。",
    "いろいろ注文が多くてうるさかったでしょう。",
    "壺のなかのクリームを顔や手足にすっかり塗ってください。",
]
vectorizer = CountVectorizer(analyzer="char", ngram_range=(2, 2))
vectors = vectorizer.fit_transform(sentences)
print("2 文字の組の種類:", len(vectorizer.vocabulary_))
print(cosine_similarity(vectors).round(2))
EOF
python3 sentences.py
```

```text
2 文字の組の種類: 65
[[1.   0.17 0.08]
 [0.17 1.   0.  ]
 [0.08 0.   1.  ]]
```

表の i 行 j 列が、i 番めと j 番めの文のコサイン類似度です。「注文」「でしょう」などの組が共通する 1 番めと 2 番めは、3 番めより近くなりました。ただし、この数え方では、同じ字を使わない言いかえは近くなりません。LLM の埋め込みは、意味の近さを学ぶので、言いかえも近くなります。

### 次の文字を当てる

前の 2 文字ごとに、次に来た文字を数えます。この数え方を、**文字の n-gram**（ここでは 3 文字の組なので 3-gram）と呼びます。数えた回数の log を点数にしてソフトマックスに通すと、温度 1 のときに、ちょうど回数の割合が確率になります。

```bash
cat > ngram.py <<'EOF'
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

lines = Path("/labs/ai/text/chumon.txt").read_text(encoding="utf-8").splitlines()
text = "".join(line.strip() for line in lines)

counts = defaultdict(Counter)
for i in range(len(text) - 2):
    counts[text[i : i + 2]][text[i + 2]] += 1


def softmax(logits, temperature=1.0):
    e = np.exp(np.asarray(logits) / temperature)
    return e / e.sum()


def next_chars(context, temperature=1.0):
    """前の 2 文字のあとに来た文字と、その確率"""
    found = counts[context[-2:]]
    chars = list(found)
    return chars, softmax(np.log(list(found.values())), temperature)


def generate(start, length, temperature, seed=0):
    rng = np.random.default_rng(seed)
    out = start
    for _ in range(length):
        chars, p = next_chars(out, temperature)
        if not chars:
            break
        out += chars[rng.choice(len(chars), p=p)]
    return out
EOF
cat > next.py <<'EOF'
import sys

from ngram import next_chars

for t in (0.5, 1.0, 2.0):
    chars, p = next_chars(sys.argv[1], t)
    ranked = sorted(zip(chars, p), key=lambda pair: -pair[1])
    print(f"温度 {t}:  " + "  ".join(f"{c} {q:.2f}" for c, q in ranked))
EOF
python3 next.py 料理
```

```text
温度 0.5:  店 0.70  に 0.17  屋 0.04  は 0.04  を 0.04
温度 1.0:  店 0.44  に 0.22  屋 0.11  は 0.11  を 0.11
温度 2.0:  店 0.31  に 0.22  屋 0.16  は 0.16  を 0.16
```

「料理」のあとには、「店」が 4 回、「に」が 2 回、ほかが 1 回ずつ来ていました。温度 1 では回数の割合のまま、温度 0.5 では「店」がもっと強くなり、温度 2 では差が小さくなります。

> [!NOTE]
> この `softmax` は、点数がとても大きいと `np.exp` があふれて、答えが `nan`（数ではない）になります。点数のうち、いちばん大きい値を先に全部から引いてから exp すれば、あふれません。引いても確率は変わりません（分子と分母に、同じ数が掛かるだけだからです）。

### 温度を変えて、文を作る

「二人の紳士は」から始めて、50 文字を書かせます。乱数の種を 2 つ変えて、2 回ずつ作ります。

```bash
cat > write.py <<'EOF'
import sys

from ngram import generate

temperature = float(sys.argv[1])
for seed in (0, 1):
    print(f"種 {seed}: {generate('二人の紳士は', 50, temperature, seed)}")
EOF
python3 write.py 0.2
```

```text
種 0: 二人の紳士は、「注文が多くてうるさ。親分の書きような犬がふうと吹いてありました。「どうものは、「いや、わざわざわ
種 1: 二人の紳士は、「おおい、いらっしゃい。」「そうだ。」「そうだ、とろう。」「そうだ。」「そうだ。」「そうだ。」「そ
```

温度 0.2 では、種 0 は「わざわざ…」、種 1 は「「そうだ。」」のくり返しにはまりました。確率の高い字ばかりを選ぶので、一度くり返しに入ると抜けられません。

```bash
python3 write.py 1.0
python3 write.py 2.0
```

```text
種 0: 二人の紳士は顔をしても、おおい、いって見ると戸の裏側には長い柄のついたブラシが置いてあっちをのぞいてあったり、犬
種 1: 二人の紳士は顔をしながら喰べたいどうものは、どうもそうだ、とろう。」「へい、いらって見くびっくらが、また黒い台が
種 0: 二人の紳士は顔をしてあげましたがたって見ると戸の裏側には黒塗りのようがこっそり顔へ塗るふるえ、東京の大きなかない
種 1: 二人の紳士は顔をしながら一人の若いお方は、「お客さま方を待ってそれはロシア式だ。見るとたし腹は空いて泣いています
```

温度を上げると、種ごとにちがう文になります。どれも物語のどこかで見たような言い回しをつないだ文で、意味はつながりません。前の 2 文字しか見ていないからです。LLM が長い文の意味を保てるのは、注意で前の言葉を全部見ているからです。

## ミッション：温度をあやつれ

文を作る道具 `generate.py` に、次の文字を選ぶ部品 `sampling.py` を入れます。`sampling.py` の 2 つの関数を書きましょう。

| 関数 | すること |
|---|---|
| `softmax(logits, temperature)` | 点数の並びを、温度で調整した確率の並びにする。点数が 1000 のような大きな数でも、あふれないようにする |
| `sample_top_k(logits, k, temperature, rng)` | 点数の高い k 個だけを候補に残し、温度付きの確率で 1 つ選び、もとの並びでの番号を返す |

`lab check` は、そのたびにちがう点数の並びを作り、あなたの関数の答えを、正しい確率と数で比べます。選ぶ関数は 4000 回ずつ動かし、確率どおりの割合で選んでいるかを確かめます。

```bash
lab start ai-05
```

作業場所の `sampling.py` は、関数の名前と説明だけの下書きです。

```bash
cd ~/missions/ai-05
cat sampling.py
```

```text
"""言語モデルが次の文字を選ぶときの、温度付きのソフトマックスと、top-k のサンプリング。"""


def softmax(logits, temperature=1.0):
    """点数の並び logits を、温度で調整した確率の並びにする（合計は 1）。

    logits に 1000 のような大きな数があっても、あふれずに計算できるようにする。
    """
    raise NotImplementedError("softmax を書きましょう")


def sample_top_k(logits, k, temperature, rng):
    """点数の高い k 個だけを候補に残し、温度付きの確率で 1 つ選んで、その番号を返す。

    rng は numpy の乱数の道具（np.random.default_rng() で作ったもの）。
    """
    raise NotImplementedError("sample_top_k を書きましょう")
```

書けたら、`python3 generate.py 0.8 5`（温度 0.8、k = 5）で文を作ってみてから、採点します。

<!-- doctest: fails -->
```bash
lab check ai-05
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint ai-05` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

softmax は、点数を温度で割ってから exp し、合計で割ります。点数が 1000 だと exp があふれるので、先にいちばん大きい値を引きます（確率は変わりません）。

</details>

<details markdown="1">
<summary>答えの例</summary>

`np.argsort(logits)[::-1][:k]` で、点数の高い順に k 個の番号を取り出します。その k 個だけで softmax をして、`rng.choice` で 1 つ選びます。返すのは、k 個の中の何番めかではなく、もとの並びでの番号です。

```bash
cd ~/missions/ai-05
cat > sampling.py <<'EOF'
"""言語モデルが次の文字を選ぶときの、温度付きのソフトマックスと、top-k のサンプリング。"""

import numpy as np


def softmax(logits, temperature=1.0):
    z = np.asarray(logits, dtype=float) / temperature
    e = np.exp(z - z.max())
    return e / e.sum()


def sample_top_k(logits, k, temperature, rng):
    logits = np.asarray(logits, dtype=float)
    top = np.argsort(logits)[::-1][:k]
    p = softmax(logits[top], temperature)
    return int(top[rng.choice(len(top), p=p)])
EOF
python3 generate.py 0.8 5
lab check ai-05
```

</details>

## まとめ

| 言葉 | 意味 |
|---|---|
| LLM | 次の言葉を当てることをくり返して、文を書くモデル |
| トークン・BPE | 文を切ったかけら・よく出る組をくっつけてトークンを作るやり方 |
| 埋め込み・コサイン類似度 | 言葉を表す数の並び・2 つの並びの向きの近さ |
| ソフトマックス・温度 | 点数を確率にする関数・確率の分かれ具合を変える数 |
| top-k | 点数の高い k 個だけから選ぶやり方 |
| 注意・Transformer | 前の言葉のどれに注目するかを決めるしくみ・それを重ねたモデル |

[ボス戦へ →](boss.md)
