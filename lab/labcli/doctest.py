"""教材の ```bash のブロックを、上から順に 1 つのシェルで流し、書いてあるとおりに動くかを確かめる。

ブロックの直前に、次の印（HTML のコメント。画面には出ない）を置ける。
  <!-- doctest: skip -->   流さない（top や vim のように、人が操作するもの）
  <!-- doctest: fails -->  失敗するのが正しい（権限が無いと断られる例など）
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path

FENCE = re.compile(r"^(?P<indent>\s*)(?P<fence>`{3,}|~{3,})\s*(?P<lang>[\w+-]*)")
MARK = re.compile(r"^\s*<!--\s*doctest:\s*(?P<mode>skip|fails)\s*-->\s*$")
BLOCK_LIMIT = 180
START = "\x1edoctest-block "


@dataclass(frozen=True)
class Block:
    line: int
    code: str
    mode: str  # run・fails・skip


def extract(markdown: str) -> list[Block]:
    lines = markdown.splitlines()
    blocks: list[Block] = []
    index = 0
    while index < len(lines):
        match = FENCE.match(lines[index])
        if not match:
            index += 1
            continue
        indent, fence, lang = match["indent"], match["fence"], match["lang"]
        start = index
        body: list[str] = []
        index += 1
        while index < len(lines):
            closing = lines[index].strip()
            if closing.startswith(fence[0] * len(fence)) and not closing.strip(fence[0]):
                break
            line = lines[index]
            body.append(line[len(indent) :] if line.startswith(indent) else line.lstrip())
            index += 1
        index += 1
        if lang != "bash":
            continue
        mode = "run"
        back = start - 1
        while back >= 0 and not lines[back].strip():
            back -= 1
        if back >= 0 and (mark := MARK.match(lines[back])):
            mode = mark["mode"]
        blocks.append(Block(line=start + 1, code="\n".join(body), mode=mode))
    return blocks


def script(blocks: list[Block], workdir: Path) -> str:
    parts = [
        "set -o pipefail",
        "set -E",
        "cd ~",
        "trap 'echo \"DOCTEST FAIL: 終了コード $?\"; exit 1' ERR",
    ]
    for number, block in enumerate(blocks, start=1):
        where = f"{number} {block.line}"
        if block.mode == "skip":
            continue
        parts.append(f"printf '{START}{where}\\n'")
        if block.mode == "fails":
            path = workdir / f"block{number}.sh"
            path.write_text(block.code + "\n", encoding="utf-8")
            parts.append(
                f"if bash -eo pipefail {path}; then "
                f"echo 'DOCTEST FAIL: 失敗するはずが、成功しました'; exit 1; fi"
            )
        else:
            parts += ["set -e", block.code, "set +e"]
    parts.append(f"printf '{START}done\\n'")
    return "\n".join(parts) + "\n"


def run(path: Path, limit: int = BLOCK_LIMIT) -> bool:
    """1 つのファイルを流す。全部が書いてあるとおりに動けば True。"""
    blocks = extract(path.read_text(encoding="utf-8"))
    runnable = [block for block in blocks if block.mode != "skip"]
    print(f"📄 {path}（流すブロック {len(runnable)} 個、飛ばす {len(blocks) - len(runnable)} 個）")
    if not runnable:
        return True
    with tempfile.TemporaryDirectory(prefix="doctest-") as temp:
        workdir = Path(temp)
        (workdir / "doc.sh").write_text(script(blocks, workdir), encoding="utf-8")
        process = subprocess.Popen(
            ["bash", str(workdir / "doc.sh")],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            start_new_session=True,
            env={**os.environ, "HOME": os.environ.get("LAB_HOME", os.path.expanduser("~"))},
        )
        current = {"where": "", "since": time.monotonic(), "done": False}

        def read() -> None:
            assert process.stdout is not None
            for line in process.stdout:
                if line.startswith(START):
                    where = line[len(START) :].strip()
                    if where == "done":
                        current["done"] = True
                        continue
                    number, lineno = where.split()
                    current.update(
                        where=f"ブロック {number}（{lineno} 行目）", since=time.monotonic()
                    )
                    print(f"  ▶ {current['where']}")
                else:
                    print(f"    {line}", end="")

        reader = threading.Thread(target=read, daemon=True)
        reader.start()
        timed_out = False
        while process.poll() is None:
            if time.monotonic() - current["since"] > limit:
                timed_out = True
                os.killpg(process.pid, signal.SIGKILL)
                break
            time.sleep(0.2)
        process.wait()
        reader.join(timeout=5)
        try:
            # ブロックが裏で起こしたもの（サーバーなど）を残さない。
            # sudo で起こしたものだけが残ると、学ぶ人の権限では止められない
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    if timed_out:
        print(f"  ❌ {current['where']} が {limit} 秒で終わりませんでした")
        return False
    if process.returncode != 0 or not current["done"]:
        print(f"  ❌ {current['where']} で止まりました")
        return False
    print("  ✅ すべて書いてあるとおりに動きました")
    return True
