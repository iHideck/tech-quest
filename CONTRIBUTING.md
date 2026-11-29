# 教材の書き方

レッスン・図・ミッション・遊べる図の書き方の決まりです。手本は [Linux の 01](docs/linux/01-shell.md) と、そのミッション [labs/linux/missions/01](labs/linux/missions/01) です。

## ファイルの置き場所

| 場所 | 中身 |
|---|---|
| `docs/<コース>/README.md` | コースの入口 |
| `docs/<コース>/01-*.md`〜`05-*.md` | レッスン |
| `docs/<コース>/boss.md` | ボス戦（コースの最後のミッション） |
| `docs/<コース>/playground.md` | 遊べる図のページ |
| `docs/<コース>/images/*.svg` | 図 |
| `docs/assets/playgrounds/<コース>.js` | 遊べる図の本体 |
| `labs/<コース>/` | レッスンで動かすプログラムやデータ。コンテナの中では `/labs/<コース>/` |
| `labs/<コース>/missions/<01〜05 か boss>/` | ミッション |
| `mkdocs.yml` | サイトのページの並び。ページを足すときだけ直す |

コースの id は `linux`・`network`・`ai`・`physical-ai`・`iot`・`blockchain` です。

## コースの入口

`docs/<コース>/README.md` には、次の順に書きます。

1. `# <絵文字> <コース名>` と、このコースで何ができるようになるかを 1〜2 文
2. コースの地図の図（レッスン 01〜05 とボス戦が、1 本の道に並ぶ SVG）
3. レッスンの表（列は「回」「題」「ミッション」。題はレッスンへのリンク）
4. 始める前に知っておくとよいこと（ほかのコースのレッスンなど）
5. [遊べる図](docs/linux/playground.md) へのリンク

## レッスンの型

```markdown
# 01 題名

1〜2 文の導入。この回で、次のことができるようになります。

- できるようになること（3 つほど）

## しくみ

図と短い説明。

## やってみよう

### 小見出し

（打つコマンド → 出力の例 → 何が起きたかの説明、をくり返す）

## ミッション：<ミッションの名前>

（何をすればクリアか。lab start → 自分で解く → lab check。ヒントと答えの例は <details> に入れる）

## まとめ

（覚えたコマンドや言葉の表）

[つぎのレッスンへ →](02-xxx.md)
```

ボス戦（`boss.md`）は、場面の説明（何が起きていて、何を直せばよいか）・ミッション・ヒント・答えの例を書きます。それまでのレッスンで覚えたことだけで解けるようにします。

## 文の書き方

- です・ます で書きます。1 文は短くし、1 つのことだけを書きます
- 初めて出す言葉は **太字** にし、1 文で説明します。英語の言葉は「ルーター（router）」のように書きます
- 漢語より和語を選びます（確かめる・足す・消す・打つ）
- 日付や「最新」「現在」など、時間がたつと古くなる言葉を書きません
- 書く事実は、コンテナで確かめた結果か、出典のあるものだけにします。法令とお金の話は、一次資料（e-Gov の法令・省庁の資料）で確かめたものだけを、出典を付けて書きます
- GitHub の画面でも読めるように書きます
  - 注意書きは `> [!NOTE]`・`> [!TIP]`・`> [!WARNING]` を使います
  - 折りたたみは `<details markdown="1"><summary>ヒント</summary>`（直後に空の行）を使います
  - サイトでしか読めない `!!!`・`???`・`===` は使いません（`make check` が止めます）

## コマンドの書き方

- 学ぶ人が打つコマンドは ` ```bash `、出力の例は ` ```text ` に書きます。`$` などのプロンプトは付けません（そのままコピーできるように）
- ` ```bash ` のブロックは、`make test` が上から順に 1 つのシェルで流して、書いてあるとおりに動くかを確かめます。`cd` や変数は、次のブロックに続きます
- 読むだけのコード（スクリプトの中身など）は ` ```sh `・` ```python ` に書きます。流されません
- ` ```python ` のブロックは、`make check` が ruff の書式にそろっているかを確かめます。`uv run ruff format docs` でそろえられます
- ブロックの直前に印を置けます

| 印 | 使うとき |
|---|---|
| `<!-- doctest: skip -->` | 人が操作するもの（`top`・`less`・`vim`・`man`、Ctrl+C で止めるもの） |
| `<!-- doctest: fails -->` | 失敗するのが正しい例（権限が無くて断られる、など） |

- `ll` などのエイリアスは使いません
- ファイルを作る手順は、エディタではなく `cat > ファイル <<'EOF'` で書きます（そのまま流せるように）
- サーバーなど動き続けるものは `&` で裏に回し、使い終わったら `kill $!` で止めます。`kill %1` だと、前に裏に回したものが終わっていても 1 番に残り、サーバーが 2 番になって止まらないことがあります。1 つのブロックは 180 秒以内に終わるようにします
- 裏に回したものが終わるのを待つときは、`wait $!` を使います。`wait` だけだと失敗しても 0 が返り、`wait %1` は先に終わっていると「no such job」で失敗します
- 決まった時間だけ動かす見張り（`sudo timeout 5 tcpdump … &`）は、`wait` で待ちます。時間で止まると `timeout` が 124 を返すので、`wait $!` だと失敗になります
- インターネットの外のサーバーに頼りません。相手が要るときは、コンテナの `mqtt`・`web` か、自分で起こしたサーバーを使います

## 図の描き方

1 つのレッスンに、図を 1 枚以上入れます。しくみの絵は SVG、流れや順番は Mermaid（` ```mermaid `）で描きます。図には、内容が分かる説明を付けます（`![図: …](images/xxx.svg)`）。

SVG の決まりです。

- 幅は `viewBox="0 0 800 H"`（`width="800"`）、高さは 480 まで。縦に長い図にしません
- 最初に `<title>` と `<desc>` を書きます
- 全体に白い札を敷きます: `<rect width="800" height="H" rx="16" fill="#ffffff" stroke="#e5e7eb"/>`。暗い画面でも読めるようにするためです
- 文字は `<text>` で書き、題は 20px の太字、ほかは 13px 以上にします。フォントは `font-family="'Hiragino Sans','Hiragino Kaku Gothic ProN','Noto Sans JP','Yu Gothic','Meiryo',sans-serif"`、コードは `Menlo,Consolas,monospace`
- 色は次の表から選びます。線は 2px、角の丸みは 10 です
- 外のファイル・`<script>`・`<image>` は使いません（GitHub で出ません）

| 役 | 線と濃い文字 | 塗り |
|---|---|---|
| 文字 | `#1f2937`（薄い文字は `#6b7280`） | — |
| 青 | `#2563eb` / `#1e40af` | `#dbeafe` |
| 緑 | `#16a34a` / `#166534` | `#dcfce7` |
| 橙 | `#ea580c` / `#9a3412` | `#ffedd5` |
| 紫 | `#7c3aed` / `#5b21b6` | `#ede9fe` |
| 赤 | `#dc2626` / `#991b1b` | `#fee2e2` |
| 青緑 | `#0d9488` / `#115e59` | `#ccfbf1` |
| 灰 | `#9ca3af` / `#374151` | `#f3f4f6` |

描いたら PNG にして、文字のはみ出しや重なりが無いかを目で確かめます。白い背景と暗い背景の両方に置いた絵ができます。

```sh
scripts/render-svg.sh /tmp/png docs/linux/images/*.svg
```

Mermaid には色を付けません（サイトと GitHub のテーマに任せます）。

## ミッションの作り方

ミッションは `labs/<コース>/missions/<01〜05 か boss>/` に置きます。ID は `<コース>-<フォルダ名>`（例: `linux-01`）です。

| ファイル | 中身 | 動く人 |
|---|---|---|
| `mission.toml` | 題・目標・レッスン・作業場所・ヒント | — |
| `setup.sh` | 準備（ファイルを置く、サーバーを起こす、わざと壊す）。無くてもよい | root |
| `check.sh` | できたかを確かめる。クリアなら 0 で終わる | root |
| `solve.sh` | 答えの例。`lab selftest` が使う | 学ぶ人（learner） |

```toml
title = "迷子の宝を探せ"
goal = "~/missions/linux-01/maze のどこかに隠れた treasure.txt を、~/missions/linux-01/goal に動かす"
lesson = "linux/01-shell.md"          # docs/ からのパス。このページに lab start <ID> を書く
workdir = "~/missions/linux-01"       # 無くてもよい
hints = ["1 つ目のヒント", "2 つ目", "3 つ目（ほぼ答え）"]
```

スクリプトは、どれも次の 3 行で始めます。

```sh
#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"
```

[lab/lib/mission.sh](lab/lib/mission.sh) が、`set -euo pipefail` と次の関数・環境変数を用意します。

| 名前 | 中身 |
|---|---|
| `fail "理由"` | 不合格の理由と直し方を出して終わる |
| `ok "できた点"` | できている点を出す |
| `as_learner コマンド` | 学ぶ人として動かす |
| `reset_workdir` | 作業場所を空にして作り直す |
| `require_workdir` | 作業場所が無ければ、`lab start` を案内して終わる |
| `$WORK_DIR`・`$MISSION_ID`・`$MISSION_DIR`・`$LAB_USER`・`$LAB_HOME`・`$LABS_DIR` | 作業場所・ID・このフォルダ・`learner`・`/home/learner`・`/workspace/labs` |

守ること:

- `setup.sh` は、何度流しても同じ状態になるようにします（`lab reset` でも流れます）。前に起こしたプロセスやネットワークも片付けてから作ります
- `setup.sh` で動かし続けるもの（サーバーやセンサーのまね）は、`setsid nohup <コマンド> >ログ 2>&1 </dev/null &` で入出力を切り離します。切り離さないと、`lab selftest` が出力を待ち続けて終わりません
- `check.sh` は、解く前は必ず不合格にします。不合格のときは、何が足りないかと直し方を 1 行で伝えます
- 答えの丸写しで通らないよう、毎回変わる値（合言葉など）を使います。答えは、root だけが読める `/var/lib/lab/$MISSION_ID/` に置きます。学ぶ人は `sudo` で読めてしまいますが、うっかり目に入らないようにするための置き場です
- `solve.sh` は、レッスンの「答えの例」と同じ手順にします
- MQTT の保持メッセージなど、コンテナの外に残るものは `setup.sh` で消します

`lab selftest <ID>` が「準備 → 解く前は不合格 → 解く → 合格」の順に動くかを確かめます。

## 遊べる図の作り方

`docs/<コース>/playground.md` に、次の枠を置きます。中の文は、GitHub の画面で見たときだけ出ます。

```html
<div class="playground" data-playground="linux">
<p>この図は、サイトで開くと動きます。<a href="https://ihideck.github.io/tech-quest/linux/playground/">サイトで開く</a></p>
</div>
```

本体は `docs/assets/playgrounds/<コース>.js` の ES モジュールで、`export function mount(element)` が枠の中を作ります。

- 外のライブラリや CDN を使わず、素の JavaScript と SVG（か Canvas）で書きます
- 色は Zensical の CSS 変数（`var(--md-default-fg-color)`・`var(--md-accent-fg-color)` など）を使い、明るい画面と暗い画面の両方で読めるようにします。スタイルは、要素に付けたクラスの下にだけ効かせます
- テーマの CSS（`.md-typeset svg { max-width: 100% }` など）は、遊べる図の中にも効きます。大きさを決めるときは、`.md-typeset .playground …` のように、テーマより強い指定にします
- 開いたときに、何をすればよいかが 1 文で分かるようにします
- ボタンには文字のラベルを付け、キーボードでも操れるようにします。幅 320px のスマホでも崩れないようにします
- `prefers-reduced-motion` が有効なら、動きを止めるか短くします
- 計算の部分は、画面を作る部分と分けた関数にします

`make serve-site` で開いて、触って確かめます。スマホの幅は、ブラウザの開発者ツールの端末の表示で、幅 320px と 390px にして確かめます（画面なしの Chrome は、窓の幅を 500px より狭くできないので、幅を決めた iframe に入れて撮ります）。

## 確かめ方

| コマンド | 何を確かめるか |
|---|---|
| `make check COURSE=<コース>` | 教材の形・サイトのビルド・lab コマンドの単体テスト・Python の書式 |
| `make test COURSE=<コース>` | ミッションと、教材の ` ```bash ` が、まっさらなコンテナで書いてあるとおりに動くか |
| `scripts/render-svg.sh <出力先> <図.svg>...` | 図の見た目 |

コンテナに道具を足すときは、`lab/Dockerfile`（apt）か `pyproject.toml` の `lab` の組（Python）を直し、`uv lock` を流します。
