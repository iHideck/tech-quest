"""社内チャットに届くメッセージを、作り物で作る（実在の人・会社・URL とは関係ない）。

ボス戦（ai-boss）が、ミッションのたびにちがう乱数の種で作る。
迷惑（1）とふつう（0）のどちらにも、まぎらわしい言葉（URL・無料・パスワード・急ぎ）を混ぜてある。
"""

from __future__ import annotations

import random

NAMES = [
    "佐藤",
    "鈴木",
    "高橋",
    "田中",
    "伊藤",
    "渡辺",
    "山本",
    "中村",
    "小林",
    "加藤",
    "吉田",
    "山田",
]
TIMES = ["9時", "10時", "10時半", "11時", "13時", "13時半", "14時", "15時", "16時", "17時"]
DAYS = ["明日", "あさって", "月曜", "火曜", "水曜", "木曜", "金曜", "来週の月曜", "今月末", "15日"]
MEETINGS = ["定例会議", "週次の打ち合わせ", "朝会", "振り返り", "設計レビュー", "企画会議", "1on1"]
ROOMS = ["会議室A", "会議室B", "3階の会議室", "オンライン", "大会議室", "4階の小部屋"]
TASKS = [
    "資料の確認",
    "コードのレビュー",
    "見積もりの作成",
    "議事録の作成",
    "テストの追加",
    "手順書の修正",
]
PARTS = ["ディスク", "メモリ", "CPU", "証明書", "ログの容量", "バックアップ"]
STATES = ["残りわずか", "使用率 90%", "期限切れ間近", "警告の状態", "いっぱい"]
FOODS = ["カレー", "そば", "定食屋", "パスタ", "中華", "お弁当"]
EVENTS = ["健康診断", "勉強会", "避難訓練", "ハッカソン", "新人歓迎会", "読書会"]
PAGES = ["onboarding", "release-notes", "design-doc", "faq", "meeting-notes", "runbook"]
PRIZES = ["最新のスマートフォン", "旅行券 10 万円分", "ギフト券 5 万円分", "高級和牛", "ゲーム機"]
SERVICES = [
    "ネットショップ",
    "カード会社",
    "動画サービス",
    "ネット銀行",
    "宅配便",
    "クラウドの保存サービス",
]
GOODS = ["人気の美容液", "ブランドの腕時計", "健康サプリ", "話題のイヤホン", "まとめ買いセット"]
DEADLINES = ["24 時間", "3 時間", "48 時間", "12 時間"]
AMOUNTS = ["3", "5", "10", "30", "50", "100"]


def internal_url(rng: random.Random) -> str:
    return rng.choice(
        [
            f"https://git.example.com/app/pull/{rng.randint(100, 999)}",
            f"https://wiki.example.com/{rng.choice(PAGES)}",
            f"https://ci.example.com/build/{rng.randint(1000, 9999)}",
        ]
    )


def bad_url(rng: random.Random) -> str:
    word = "".join(rng.choice("abcdefghjkmnpqrstuvwxyz") for _ in range(rng.randint(4, 7)))
    return rng.choice(
        [
            f"http://{word}.example.net/login",
            f"https://{word}-{rng.randint(10, 99)}.test/",
            f"http://{word}.example.org/{rng.randint(1000, 9999)}",
        ]
    )


def ham(rng: random.Random) -> str:
    c = rng.choice
    templates = [
        lambda: f"{c(DAYS)}の{c(MEETINGS)}は{c(TIMES)}から{c(ROOMS)}で行います",
        lambda: f"{c(MEETINGS)}の資料を共有フォルダに置きました。目を通しておいてください",
        lambda: f"{c(NAMES)}さん、{c(TASKS)}ありがとうございます。助かりました！",
        lambda: f"{c(DAYS)}は通院のため、{c(TIMES)}ごろに出社します",
        lambda: f"サーバーの{c(PARTS)}が{c(STATES)}です。対応をお願いできますか",
        lambda: f"今日のお昼、{c(FOODS)}に行きませんか？",
        lambda: f"{c(EVENTS)}の申し込みは{c(DAYS)}までです。忘れずにお願いします",
        lambda: f"レビューのコメントを返しました。{internal_url(rng)}",
        lambda: f"テストが落ちています。{internal_url(rng)} を見てもらえますか",
        lambda: f"社内の{c(EVENTS)}は参加無料です。{c(DAYS)}に{c(ROOMS)}で",
        lambda: f"{c(NAMES)}さんの送別会、{c(DAYS)}に決まりました！",
        lambda: f"{c(DAYS)}の{c(MEETINGS)}、{c(TIMES)}開始に変更になりました",
        lambda: f"{c(NAMES)}さん、急ぎで{c(TASKS)}をお願いできますか",
        lambda: "パスワードの変更の期限が近いです。社内ポータルから変更してください",
        lambda: f"手順をまとめました。{internal_url(rng)} を参考にしてください",
        lambda: f"{c(TASKS)}、{c(DAYS)}までに終わりそうです",
        lambda: f"{c(NAMES)}さん、{c(MEETINGS)}の議事録を共有しました",
        lambda: f"{c(PARTS)}の警告は、もう直りました。ご心配おかけしました",
    ]
    return c(templates)()


def spam(rng: random.Random) -> str:
    c = rng.choice
    templates = [
        lambda: f"【当選】{c(PRIZES)}が当たりました！{c(DEADLINES)}以内に受け取りを {bad_url(rng)}",
        lambda: f"お客様のアカウントは停止されました。{c(DEADLINES)}以内に確認を {bad_url(rng)}",
        lambda: f"{c(AMOUNTS)}万円もらえる副業、今だけ無料で紹介中！ {bad_url(rng)}",
        lambda: f"ご注文の荷物をお届けできませんでした。再配達の手続きはこちら {bad_url(rng)}",
        lambda: f"限定{c(AMOUNTS)}名さま！{c(GOODS)}が{rng.randint(5, 9)}0%オフ",
        lambda: f"【重要】{c(SERVICES)}のお支払い情報を更新してください {bad_url(rng)}",
        lambda: f"おめでとうございます！あなたは{rng.randint(1, 9)}00万人目の訪問者です",
        lambda: f"急ぎ！{c(DEADLINES)}以内に手続きしないと、{c(SERVICES)}が使えなくなります",
        lambda: f"かんたんな作業で毎日{c(AMOUNTS)}万円！くわしくはプロフィールを見てね",
        lambda: f"未払いの料金があります。{c(DEADLINES)}以内にお支払いください",
        lambda: f"特別なご招待です。今すぐ登録で{c(AMOUNTS)}万円分のポイントをプレゼント",
        lambda: f"パスワードの有効期限が切れました。{bad_url(rng)} から再設定してください",
        lambda: f"{c(SERVICES)}からのお知らせ：不正なログインがありました {bad_url(rng)}",
        lambda: f"{c(GOODS)}が今だけ無料！送料だけでお届けします",
    ]
    return c(templates)()


def new_ham(rng: random.Random) -> str:
    """学習用には出てこない、ふつうのメッセージの言い回し"""
    c = rng.choice
    templates = [
        lambda: f"{c(EVENTS)}の写真を共有フォルダに入れました！",
        lambda: f"{c(DAYS)}の{c(MEETINGS)}ですが、{c(ROOMS)}に変わりました",
        lambda: f"ビルドが通りました。{internal_url(rng)}",
        lambda: f"{c(NAMES)}さん、{c(TASKS)}の件で少し相談できますか？",
        lambda: f"{c(PARTS)}の監視の設定を見直しました。{internal_url(rng)}",
        lambda: f"{c(EVENTS)}のお弁当は無料で出るそうです",
    ]
    return c(templates)()


def new_spam(rng: random.Random) -> str:
    """学習用には出てこない、迷惑メッセージの新しい手口"""
    c = rng.choice
    templates = [
        lambda: f"今すぐ登録！{c(AMOUNTS)}万円が当たるチャンス {bad_url(rng)}",
        lambda: f"{c(SERVICES)}のご利用が制限されています。解除はこちら {bad_url(rng)}",
        lambda: f"【お知らせ】{c(PRIZES)}のプレゼントに選ばれました！ {bad_url(rng)}",
        lambda: f"在宅で月{c(AMOUNTS)}万円かせげる方法を、無料で教えます！",
        lambda: f"{c(SERVICES)}のポイントが{c(DEADLINES)}で消えます。今すぐ確認 {bad_url(rng)}",
        lambda: f"本人確認が終わっていません。{c(DEADLINES)}以内に手続きを {bad_url(rng)}",
    ]
    return c(templates)()


def make(
    rng: random.Random, count: int, spam_rate: float = 0.3, new_rate: float = 0.0
) -> list[tuple[int, str]]:
    """(迷惑なら 1・ふつうなら 0, 本文) の並びを返す。

    new_rate の割合で、学習用には出てこない言い回し（新しい手口）を混ぜる。
    """
    rows = []
    for _ in range(count):
        is_spam, is_new = rng.random() < spam_rate, rng.random() < new_rate
        if is_spam:
            rows.append((1, new_spam(rng) if is_new else spam(rng)))
        else:
            rows.append((0, new_ham(rng) if is_new else ham(rng)))
    return rows
