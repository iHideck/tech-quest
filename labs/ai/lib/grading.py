"""AI コースのミッションの採点で使う道具。

採点は root で動く。学ぶ人が書いたコードは、学ぶ人の権限で別のプロセスとして動かし、
答え（/var/lib/lab/ の中）を読めないようにする。
"""

from __future__ import annotations

import json
import subprocess
import sys

# 読み込みの控え（.pyc）を読まず書かない。字数の同じ直し（y - out → out - y など）が
# 1 秒の中で起きると、Python は控えが古いと気づけず、直す前のコードで採点してしまう
NO_CACHE = ["-B", "-X", "pycache_prefix=/nonexistent"]


def run_learner(user: str, work: str, args: list[str], stdin: str, timeout: int = 120):
    """python3 <args> を、作業場所で学ぶ人の権限で動かす。

    うまくいけば (標準出力, None)、だめなら (None, 学ぶ人に見せる理由) を返す。
    """
    try:
        run = subprocess.run(
            ["sudo", "-u", user, "-H", "--", sys.executable, *NO_CACHE, *args],
            input=stdin,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=work,
        )
    except subprocess.TimeoutExpired:
        return None, f"{timeout} 秒たっても終わりませんでした"
    if run.returncode != 0:
        lines = run.stderr.strip().splitlines() or ["（エラーの文がありません）"]
        return None, f"エラーになりました: {lines[-1]}"
    return run.stdout, None


def ask_learner(user: str, work: str, script: str, payload, timeout: int = 120):
    """script を「script learner <work>」として動かし、payload を JSON で渡して答えを受け取る。"""
    stdin = json.dumps(payload, ensure_ascii=False)
    out, problem = run_learner(user, work, [script, "learner", work], stdin, timeout)
    if problem:
        return None, problem
    try:
        return json.loads(out), None
    except json.JSONDecodeError:
        return None, "答えを受け取れませんでした"


def serve(answer) -> None:
    """学ぶ人の側。標準入力の JSON を answer に渡し、その戻り値を JSON で返す。

    学ぶ人のコードの print が答えに混ざらないよう、動かしている間の出力は stderr に回す。
    """
    out = sys.stdout
    sys.stdout = sys.stderr
    result = answer(json.load(sys.stdin))
    sys.stdout = out
    json.dump(result, out, ensure_ascii=False)
