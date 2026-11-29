# はじめかた

コマンドは、練習用の Linux（コンテナ）の中で打ちます。始め方は 2 つあります。

| 始め方 | 要るもの | 向いている人 |
|---|---|---|
| [ブラウザだけで始める](#codespaces) | GitHub のアカウント | まず試したい人・Windows の人 |
| [自分の PC で始める](#docker) | Docker Desktop | 何度もじっくり使いたい人 |

![図: あなたの PC やブラウザの中に、練習用の Linux（lab）と、相手役のサーバー（mqtt・web）が立ち上がる](assets/images/lab-overview.svg)

<a id="codespaces"></a>

## ブラウザだけで始める（GitHub Codespaces）

1. 次のボタンを押します。GitHub にログインしていなければ、ログインします

    [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/iHideck/tech-quest?quickstart=1)

2. 「Create new codespace」を押します。初めては、準備に数分かかります
3. 画面の下にターミナルが開き、「ようこそ！」と出たら準備完了です

Codespaces は、GitHub の無料枠の中で使えます。使い終わったら、[github.com/codespaces](https://github.com/codespaces) で止めておくと、枠を節約できます。

<a id="docker"></a>

## 自分の PC で始める（Docker Desktop）

1. [Docker Desktop](https://www.docker.com/products/docker-desktop/) を入れて、起動します
2. ターミナル（Windows は WSL の Ubuntu）で、次を打ちます

    <!-- doctest: skip -->
    ```bash
    git clone https://github.com/iHideck/tech-quest.git
    cd tech-quest
    make start
    make enter
    ```

3. 「ようこそ！」と出たら準備完了です。`learner@lab:~$` と出ている間は、練習用の Linux の中にいます

`make` が無いときは、`make start` のかわりに `docker compose up -d --build`、`make enter` のかわりに `docker compose exec lab bash` を打ちます。

| コマンド（自分の PC で打つ） | 何をするか |
|---|---|
| `make start` | 練習用の Linux を起こす。初めては数分かかる |
| `make enter` | 練習用の Linux に入る。出るときは `exit` |
| `make stop` | 止める。作ったファイルと進み具合は残る |
| `make reset` | ホームのファイルを消して、まっさらに戻す。進み具合は残る |

## lab コマンドで遊ぶ

練習用の Linux の中では、`lab` コマンドでミッションに挑めます。

| コマンド | 何をするか |
|---|---|
| `lab` | 進み具合と、つぎのミッションを見る |
| `lab list` | ミッションの一覧を見る |
| `lab start linux-01` | ミッションを始める。必要なファイルやサーバーを準備する |
| `lab check linux-01` | できたかを確かめる |
| `lab hint linux-01` | ヒントを 1 つずつ見る |
| `lab reset linux-01` | ミッションを最初からやり直す |

最初のミッションは、[Linux の 01](linux/01-shell.md) にあります。

## 困ったとき

| こんなとき | どうするか |
|---|---|
| `make start` で「port is already allocated」と出る | ほかのアプリが同じポートを使っています。`WEB_PORT=18080 MQTT_PORT=11883 MQTT_WS_PORT=19001 make start` のように、空いている番号にします |
| `make start` がとても遅い・止まる | Docker Desktop の設定で、メモリを 4GB 以上にします |
| 何をしても直らない | `make reset` で、まっさらに戻します |
