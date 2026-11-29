# 03 ブロックをつなぐ

**ブロックチェーン**は、取引などのデータを入れた**ブロック**を、ハッシュで 1 列につないだものです。この回では、小さなチェーンを作って動かし、書きかえがなぜばれるのかを確かめます。この回で、次のことができるようになります。

- ブロックの中身と、ブロックどうしがつながるしくみを説明できる
- チェーンを書きかえると、後ろが全部崩れることを確かめる
- マークルツリーで、たくさんのデータを 1 つのハッシュにまとめる

## しくみ

### ブロックの中身

![図: ブロックは、番号・前のハッシュ・マークルルート・ナンスが入ったヘッダーと、データが入った本体でできている。データはまとめてマークルルートになり、ヘッダーを SHA-256 にかけた値がこのブロックのハッシュになる。このハッシュは、次のブロックの前のハッシュになる](images/block-anatomy.svg)

ブロックは、**ヘッダー**と**本体**でできています。

| 部分 | 中身 |
|---|---|
| 番号 | 何番目のブロックか。最初は 0 |
| 前のハッシュ | 1 つ前のブロックのハッシュ |
| マークルルート | 本体のデータ全部を、1 つにまとめたハッシュ（あとで説明します） |
| ナンス | マイニングで使う数。[04](04-mining.md) で使うので、この回は 0 のまま |
| 本体 | 取引などのデータ |

ヘッダーを SHA-256 にかけた値が、そのブロックの**ハッシュ**です。この回で使う道具は、ヘッダーを `番号|前のハッシュ|マークルルート|ナンス` という 1 行の文字にして、SHA-256 にかけます。

### 前のハッシュでつながる

![図: 上の段では、どのブロックも 1 つ前のブロックのハッシュを前のハッシュとして覚え、鎖のようにつながっている。下の段では #2 のデータを書きかえたので #2 のハッシュが変わり、#3 が覚えている前のハッシュと合わなくなる](images/chain-links.svg)

どのブロックも、1 つ前のブロックのハッシュを覚えています。最初のブロックだけは前が無いので、前のハッシュを 0 が 64 個の値にします。最初のブロックを、**ジェネシスブロック**（はじまりのブロック）と呼びます。

途中のブロックを書きかえると、そのブロックのハッシュが変わります（[01](01-hash.md) のなだれ効果です）。すると、次のブロックが覚えている「前のハッシュ」と合わなくなります。前のブロックが信用できなければ、そのあとに続くブロックも信用できません。1 つ書きかえると、後ろが全部崩れます。

### マークルツリー

![図: 4 つのデータをそれぞれ SHA-256 にかけて葉にし、2 つずつつないでハッシュにして段 1 を作り、段 1 の 2 つをつないでハッシュにしたものがマークルルートになる。bob -> carol 3 を書きかえると、その葉と段 1 と根のハッシュが変わり、ほかは変わらない](images/merkle-tree.svg)

1 つのブロックには、取引がたくさん入ります。全部を 1 つのハッシュにまとめるのが、**マークルツリー**です。

1. データを 1 つずつ SHA-256 にかけます。これを**葉**と呼びます
2. 葉を 2 つずつ組にして、2 つのハッシュをつないだ文字を SHA-256 にかけます。数が奇数の段は、最後のハッシュを自分自身と組にします
3. 1 つになるまでくり返します。最後の 1 つが**マークルルート**（根）です

データが 1 つでも変わると、葉から根までの道のハッシュが変わります。だから、ヘッダーのマークルルートを見れば、本体のデータが書きかえられていないかが分かります。

根と、道の途中のハッシュをいくつか見せるだけで、「この取引は、このブロックに入っている」と示すこともできます。全部のデータを持たない、軽い道具でも確かめられます。

## やってみよう

### 道具を使う準備

この回からは、Python で書いた小さなブロックチェーンの道具 `minichain` を使います。道具は `/labs/blockchain/minichain` にあります。

```bash
export PYTHONPATH=/labs/blockchain
python3 -m minichain
```

```text
使い方: python3 -m minichain <サブコマンド> …

  new <ファイル> [--difficulty N]      はじまりのブロックだけのチェーンを作る
  add <ファイル> <データ>…             データを入れたブロックを掘って、後ろにつなぐ
  show <ファイル>                      ブロックを並べて見る
  verify <ファイル>                    正しくつながっているかを確かめる
  rehash <ファイル> <番号> [--to-end]  ブロックを作り直す（書きかえをごまかす人のまね）
  merkle <データ>…                     マークルツリーを作って見る
  mine <文字> [--difficulty N]         文字の後ろに付けるナンスを探す
  node --port <番号> --chain <ファイル> [--peer <URL>]…   チェーンを持つノードを動かす

--difficulty は、ハッシュの頭に並べる 0 の数です（0 なら条件なし）。
```

`python3 -m 名前` は、Python の道具を名前で動かす書き方です。**PYTHONPATH** は、Python が道具を探す場所です。ターミナルを開き直したら、`export` をもう一度打ちます。

> [!TIP]
> 毎回打つのが面倒なら、`echo 'export PYTHONPATH=/labs/blockchain' >> ~/.bashrc` で、シェルの設定ファイルに書いておけます。

### チェーンを作る

はじまりのブロックだけのチェーンを作り、取引を入れたブロックを 4 つつなぎます。

```bash
mkdir -p ~/chain-lab
cd ~/chain-lab
python3 -m minichain new chain.json
python3 -m minichain add chain.json "alice -> bob 5"
python3 -m minichain add chain.json "bob -> carol 3"
python3 -m minichain add chain.json "carol -> dave 1"
python3 -m minichain add chain.json "dave -> alice 2"
```

```text
✅ chain.json を作りました（難しさ 0、条件なし）
   #0 はじまりのブロック
   ハッシュ a1ebe225e1563bdbe0ae3ced9e630e9959fa2bb77bbf1d56623f001ff01a1c97
✅ #1 をつなぎました（alice -> bob 5）
   ハッシュ a4c4c19d1d3177336e34cf98236dfa6307cda95744a1af8fa25fb590c1e6bc3c
✅ #2 をつなぎました（bob -> carol 3）
   ハッシュ 90714688015893c973e67d44b665e11de080df1be10f26fc658869f87b146ba7
✅ #3 をつなぎました（carol -> dave 1）
   ハッシュ f2ae2d3802541cbf546bd0ea69e188a10c0d5583835543e5eabd03ce7288a174
✅ #4 をつなぎました（dave -> alice 2）
   ハッシュ 037564ddeee64c086857c03c53f0d356238a598c1fe748671261cdbd55b15505
```

`alice -> bob 5` は「alice が bob に 5 コイン送る」という取引のつもりです。ハッシュは、あなたの画面でも同じになります。中身が同じなら、ハッシュも同じだからです。

### チェーンを見る

```bash
python3 -m minichain show chain.json
```

```text
chain.json  難しさ 0（条件なし）  ブロック 5 個

#0  前のハッシュ 000000000000…  ハッシュ a1ebe225e156…  ナンス 0
    はじまりのブロック
#1  前のハッシュ a1ebe225e156…  ハッシュ a4c4c19d1d31…  ナンス 0
    alice -> bob 5
#2  前のハッシュ a4c4c19d1d31…  ハッシュ 907146880158…  ナンス 0
    bob -> carol 3
#3  前のハッシュ 907146880158…  ハッシュ f2ae2d380254…  ナンス 0
    carol -> dave 1
#4  前のハッシュ f2ae2d380254…  ハッシュ 037564ddeee6…  ナンス 0
    dave -> alice 2
```

ハッシュは頭の 12 文字だけを出しています。#0 のハッシュが #1 の前のハッシュに、#1 のハッシュが #2 の前のハッシュに、と並んでいるのが分かります。

### ハッシュを手で確かめる

チェーンは JSON のファイルです。`jq` で、#1 のブロックを見てみましょう。`jq` は、JSON から一部を取り出す道具です。`.blocks[1]` は「blocks の 1 番目」という意味です。

```bash
jq '.blocks[1]' chain.json
```

```text
{
  "index": 1,
  "prev": "a1ebe225e1563bdbe0ae3ced9e630e9959fa2bb77bbf1d56623f001ff01a1c97",
  "merkle": "2bff7b9f8ea818ddf1f6704a9aa842c876ec19f49fc087faf12b3e38e1770458",
  "nonce": 0,
  "hash": "a4c4c19d1d3177336e34cf98236dfa6307cda95744a1af8fa25fb590c1e6bc3c",
  "data": [
    "alice -> bob 5"
  ]
}
```

ヘッダーを `番号|前のハッシュ|マークルルート|ナンス` の 1 行にして、SHA-256 にかけます。

```bash
jq -r '.blocks[1] | "\(.index)|\(.prev)|\(.merkle)|\(.nonce)"' chain.json
jq -j '.blocks[1] | "\(.index)|\(.prev)|\(.merkle)|\(.nonce)"' chain.json | sha256sum
```

```text
1|a1ebe225e1563bdbe0ae3ced9e630e9959fa2bb77bbf1d56623f001ff01a1c97|2bff7b9f8ea818ddf1f6704a9aa842c876ec19f49fc087faf12b3e38e1770458|0
a4c4c19d1d3177336e34cf98236dfa6307cda95744a1af8fa25fb590c1e6bc3c  -
```

`\(.index)` は、そこに値を入れる書き方です。`-r` は文字をそのまま出し、`-j` はさらに最後の改行を付けません（[01](01-hash.md) の `printf` と同じ理由です）。SHA-256 の値が、`"hash"` と同じになりました。

データが 1 つだけのときは、そのハッシュがマークルルートです。

```bash
printf 'alice -> bob 5' | sha256sum
```

```text
2bff7b9f8ea818ddf1f6704a9aa842c876ec19f49fc087faf12b3e38e1770458  -
```

`"merkle"` と同じです。

### マークルツリーを作る

データを 4 つ渡して、マークルツリーを作ります。各段のハッシュは、頭の 8 文字だけを出しています。

```bash
python3 -m minichain merkle "alice -> bob 5" "bob -> carol 3" "carol -> dave 1" "dave -> alice 2"
```

```text
葉    2bff7b9f  alice -> bob 5
葉    46c32978  bob -> carol 3
葉    34fd69e7  carol -> dave 1
葉    b85ba406  dave -> alice 2
段 1  3c0fe386  ad0b2965
段 2  37f68595
マークルルート 37f68595cea258e0ad9c74d122b06d254712aa355e39ba9c11fd91d6f28d9881
```

2 つ目のデータの `3` を `300` にします。

```bash
python3 -m minichain merkle "alice -> bob 5" "bob -> carol 300" "carol -> dave 1" "dave -> alice 2"
```

```text
葉    2bff7b9f  alice -> bob 5
葉    43d90426  bob -> carol 300
葉    34fd69e7  carol -> dave 1
葉    b85ba406  dave -> alice 2
段 1  e94cc27c  ad0b2965
段 2  6e2229ef
マークルルート 6e2229efc32d524575a47318c422c2a1104780285c48ab32c9759c61300408bd
```

変わったのは、2 つ目の葉・段 1 の左・根の 3 つだけです。図の橙の道と同じです。

### 書きかえてみる

ブロック #2 の取引 `bob -> carol 3` を、`bob -> carol 300` に書きかえた写しを作ります。`jq` の `=` は、値を入れかえる書き方です。

```bash
jq '.blocks[2].data[0] = "bob -> carol 300"' chain.json > tampered.json
```

`verify` で確かめます。

<!-- doctest: fails -->
```bash
python3 -m minichain verify tampered.json
```

```text
#0 ✅ a1ebe225e156…  はじまりのブロック
#1 ✅ a4c4c19d1d31…  alice -> bob 5
#2 ❌ データがマークルルートと合いません（データが書きかえられています）
#3 ❌ 前のブロックが正しくないので、信用できません
#4 ❌ 前のブロックが正しくないので、信用できません
❌ 5 個のうち、#2 から後ろの 3 個が正しくありません
```

書きかえた #2 から後ろが、全部崩れました。

### ハッシュも計算し直すと

書きかえた人が、ばれないように、#2 のマークルルートとハッシュを計算し直したとします。`rehash` は、そのまねをするサブコマンドです。

```bash
python3 -m minichain rehash tampered.json 2
```

```text
✅ #2 を作り直しました  ハッシュ f7c706535ace…
```

<!-- doctest: fails -->
```bash
python3 -m minichain verify tampered.json
```

```text
#0 ✅ a1ebe225e156…  はじまりのブロック
#1 ✅ a4c4c19d1d31…  alice -> bob 5
#2 ✅ f7c706535ace…  bob -> carol 300
#3 ❌ 前のハッシュが、#2 のハッシュと合いません
#4 ❌ 前のブロックが正しくないので、信用できません
❌ 5 個のうち、#3 から後ろの 2 個が正しくありません
```

ブロック #2 は、中身とハッシュがそろったので ✅ になりました。でも #3 は、書きかえる前の #2 のハッシュ（`90714688…`）を覚えています。だから #3 で、つながりが切れます。

ここで気をつけたいのは、**#3 の中身は書きかわっていない**ことです。❌ が最初に出たのは #3 でも、書きかえられたのは 1 つ前の #2 です。

### 後ろを全部作り直すと

ここで #3 の前のハッシュを直すと、#3 のハッシュが変わり、今度は #4 と合わなくなります。ごまかすには、後ろを全部作り直すしかありません。`--to-end` を付けると、指定したブロックから最後までを作り直します。

```bash
python3 -m minichain rehash tampered.json 2 --to-end
python3 -m minichain verify tampered.json
```

```text
✅ #2 を作り直しました  ハッシュ f7c706535ace…
✅ #3 を作り直しました  ハッシュ 5c7f08858b8b…
✅ #4 を作り直しました  ハッシュ 241343be0e00…
#0 ✅ a1ebe225e156…  はじまりのブロック
#1 ✅ a4c4c19d1d31…  alice -> bob 5
#2 ✅ f7c706535ace…  bob -> carol 300
#3 ✅ 5c7f08858b8b…  carol -> dave 1
#4 ✅ 241343be0e00…  dave -> alice 2
✅ 5 個のブロックが、すべて正しくつながっています
```

全部 ✅ になりました。チェーンだけを見ても、書きかえに気づけません。でも、元のチェーンと最後のハッシュを比べると、ちがいます。

```bash
jq -r '.blocks[-1].hash' chain.json tampered.json
```

```text
037564ddeee64c086857c03c53f0d356238a598c1fe748671261cdbd55b15505
241343be0e001f49c868b5203773a057a7f0d8c0ff503a0da37c573a4f44648b
```

`.blocks[-1]` は「最後のブロック」です。最後のハッシュには、それまでの全部のブロックの中身が、鎖をたどって効いています。だから、最後のハッシュ 1 つを比べるだけで、どこかが書きかえられたと分かります。

書きかえを防ぐ方法は、2 つあります。作り直しを大変にすること（[04](04-mining.md) のマイニング）と、同じチェーンをたくさんの人が持って比べること（[ボス戦](boss.md)）です。

### 道具の中を見る

`verify` は、1 つのブロックを次の順に確かめています。`labs/blockchain/minichain/chain.py` の一部です。

```python
def _block_problem(chain: Chain, i: int, block: Block) -> str | None:
    if block.index != i:
        return f"番号が #{i} になっていません"
    if not block.data:
        return "データがありません"
    if block.merkle != merkle_root(block.data):
        return "データがマークルルートと合いません（データが書きかえられています）"
    if block.hash != sha256(block.header()):
        return "ハッシュが中身と合いません"
    if not block.hash.startswith("0" * chain.difficulty):
        return f"ハッシュの頭に 0 が {chain.difficulty} 個そろっていません（掘られていません）"
    if i == 0 and block.prev != GENESIS_PREV:
        return "はじまりのブロックなのに、前のハッシュが 0 ではありません"
    if i > 0 and block.prev != chain.blocks[i - 1].hash:
        return f"前のハッシュが、#{i - 1} のハッシュと合いません"
    return None
```

どこかで合わなければ、理由を返します。このブロックが正しくても、前のブロックが正しくなければ、「信用できません」になります。

## ミッション：改ざんを見破れ

台帳 `~/missions/blockchain-03/ledger.json` には、20 個のブロックがあります。だれかが 1 つのブロックの取引を書きかえ、ばれないように、そのブロックのハッシュも計算し直しました。後ろのブロックまでは、作り直していません。

書きかえられたブロックの番号を、`~/missions/blockchain-03/answer.txt` に書きましょう。

```bash
lab start blockchain-03
```

書けたら、採点します。

<!-- doctest: fails -->
```bash
lab check blockchain-03
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint blockchain-03` を打つと、ヒントが 1 つずつ出ます。ここでは 1 つ目だけ書きます。

`export PYTHONPATH=/labs/blockchain` を打ってから、`cd ~/missions/blockchain-03` で作業場所に入り、`python3 -m minichain verify ledger.json` で台帳を確かめましょう。

</details>

<details markdown="1">
<summary>答えの例</summary>

`verify` の結果を `report.txt` に書き出し、最初の ❌ を見ます。正しくないブロックがあると、`verify` は「失敗」として終わるので、`|| true` を付けます（[01](01-hash.md) のミッションと同じです）。

```bash
cd ~/missions/blockchain-03
python3 -m minichain verify ledger.json > report.txt || true
grep -m 1 '❌' report.txt
```

```text
#13 ❌ 前のハッシュが、#12 のハッシュと合いません
```

`grep -m 1` は、合う行を 1 つ見つけたら止めます。この例では、#13 で前のハッシュが合いません。#13 の中身は書きかわっていないので、書きかえられたのは 1 つ前の #12 です。番号は毎回変わります。

手で書くなら `echo 12 > answer.txt` です。ここでは、`awk` に「最初の ❌ の番号から 1 を引く」計算を任せます。`$1` は行の 1 つ目の言葉（`#13`）で、`sub` で `#` を消してから 1 を引いています。

```bash
awk '/❌/ { sub("#", "", $1); print $1 - 1; exit }' report.txt > answer.txt
cat answer.txt
lab check blockchain-03
```

</details>

## まとめ

| コマンド・言葉 | 意味 |
|---|---|
| `python3 -m minichain new / add` | チェーンを作る・ブロックをつなぐ |
| `python3 -m minichain show / verify` | チェーンを見る・正しいか確かめる |
| `python3 -m minichain rehash` | ブロックを作り直す（書きかえをごまかす人のまね） |
| `python3 -m minichain merkle` | マークルツリーを作る |
| `jq '.blocks[1]'` | JSON の一部を取り出す |
| ヘッダー・本体 | ハッシュにかける部分と、データの部分 |
| ジェネシスブロック | チェーンの最初のブロック |
| マークルルート | 本体のデータを全部まとめた 1 つのハッシュ |

[つぎのレッスンへ →](04-mining.md)
