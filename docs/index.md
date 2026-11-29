---
hide:
  - navigation
  - toc
---

# __TITLE__

<p class="lead">エンジニアが仕事で使う 6 つの技術を、図で理解して、コマンドを打って体験し、ミッションで腕だめしする教材です。</p>

[はじめかた](start.md){ .md-button .md-button--primary }
[GitHub で見る](https://github.com/iHideck/__REPO__){ .md-button }

## コース

<div class="course-grid">
  <a class="course-card" href="linux/">
    <span class="course-emoji">🐧</span>
    <strong>Linux</strong>
    <span>サーバーをコマンドで動かす。ファイル・権限・プロセス・シェルスクリプト</span>
  </a>
  <a class="course-card" href="network/">
    <span class="course-emoji">🌐</span>
    <strong>TCP/IP ネットワーク</strong>
    <span>パケットの旅を追う。IP・ルーティング・TCP・DNS・HTTP</span>
  </a>
  <a class="course-card" href="ai/">
    <span class="course-emoji">🤖</span>
    <strong>機械学習・AI</strong>
    <span>データから学ぶしくみ。勾配降下・分類・ニューラルネット・LLM</span>
  </a>
  <a class="course-card" href="physical-ai/">
    <span class="course-emoji">🦾</span>
    <strong>フィジカルAI</strong>
    <span>現実を動かす AI。センサー・制御・経路計画・ロボットの学習</span>
  </a>
  <a class="course-card" href="iot/">
    <span class="course-emoji">📡</span>
    <strong>IoT・MQTT</strong>
    <span>モノをつなぐ。Pub/Sub・トピック・QoS・デバイス・安全</span>
  </a>
  <a class="course-card" href="blockchain/">
    <span class="course-emoji">🔗</span>
    <strong>ブロックチェーン・暗号資産</strong>
    <span>改ざんできない台帳。ハッシュ・署名・マイニング・取引</span>
  </a>
</div>

## 学び方

どのレッスンも、同じ順に進みます。

```mermaid
flowchart LR
  A["📖 図で<br>しくみを知る"] --> B["⌨️ コマンドを<br>打って試す"] --> C["🚩 ミッションに<br>挑む"] --> D["✅ lab check で<br>採点"]
```

コマンドは、練習用の Linux（コンテナ）の中で打ちます。壊しても 1 コマンドで元に戻せるので、安心して試せます。

ミッションは `lab start` で始めて、できたら `lab check` で採点します。各コースの最後には、学んだことを全部使う「ボス戦」があります。

## 遊べる図

コースごとに、触って動かせる図があります。

| コース | 遊べる図 |
|---|---|
| Linux | [パイプラインを組み立てる](linux/playground.md) |
| TCP/IP ネットワーク | [パケットの旅](network/playground.md) |
| 機械学習・AI | [ニューラルネットの遊び場](ai/playground.md) |
| フィジカルAI | [ロボットの遊び場](physical-ai/playground.md) |
| IoT・MQTT | [MQTT の遊び場](iot/playground.md) |
| ブロックチェーン | [ブロックチェーンの遊び場](blockchain/playground.md) |
