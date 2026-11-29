"""ブロックとチェーンの決まり。ハッシュ・マークルルート・マイニング・検証を、ここにまとめる。"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import time
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, replace
from pathlib import Path

GENESIS_PREV = "0" * 64
GENESIS_DATA = ("はじまりのブロック",)

Progress = Callable[[int], None]


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def short(digest: str) -> str:
    return digest[:12] + "…"


def merkle_levels(data: Sequence[str]) -> list[list[str]]:
    """葉（データ 1 つずつのハッシュ）から根まで、段ごとのハッシュを返す。

    2 つずつ組にして、つないだ文字の SHA-256 を 1 つ上の段にする。数が奇数の段は、最後を 2 回使う。
    """
    level = [sha256(item) for item in data]
    levels = [level]
    while len(level) > 1:
        if len(level) % 2:
            level = [*level, level[-1]]
        level = [sha256(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
        levels.append(level)
    return levels


def merkle_root(data: Sequence[str]) -> str:
    return merkle_levels(data)[-1][0]


def header_prefix(index: int, prev: str, merkle: str) -> str:
    """ブロックのハッシュを計算する文字の、ナンスより前の部分。"""
    return f"{index}|{prev}|{merkle}|"


@dataclass(frozen=True)
class Block:
    index: int
    prev: str
    merkle: str
    nonce: int
    hash: str
    data: tuple[str, ...]

    def header(self) -> str:
        return header_prefix(self.index, self.prev, self.merkle) + str(self.nonce)


@dataclass(frozen=True)
class Chain:
    difficulty: int
    blocks: tuple[Block, ...]

    @property
    def last(self) -> Block:
        return self.blocks[-1]


@dataclass(frozen=True)
class Mined:
    nonce: int
    hash: str
    tries: int
    seconds: float


def find_nonce(prefix: str, difficulty: int, progress: Progress | None = None) -> Mined:
    """prefix の後ろに 0, 1, 2, … と付けてハッシュし、頭に 0 が difficulty 個並ぶものを探す。"""
    target = "0" * difficulty
    base = hashlib.sha256(prefix.encode())
    started = time.perf_counter()
    for nonce in itertools.count():
        attempt = base.copy()
        attempt.update(str(nonce).encode())
        digest = attempt.hexdigest()
        if digest.startswith(target):
            return Mined(nonce, digest, nonce + 1, time.perf_counter() - started)
        if progress and nonce % 1_000_000 == 999_999:
            progress(nonce + 1)


def mine_block(
    index: int, prev: str, data: Sequence[str], difficulty: int, progress: Progress | None = None
) -> tuple[Block, Mined]:
    merkle = merkle_root(data)
    mined = find_nonce(header_prefix(index, prev, merkle), difficulty, progress)
    return Block(index, prev, merkle, mined.nonce, mined.hash, tuple(data)), mined


def new_chain(difficulty: int, progress: Progress | None = None) -> tuple[Chain, Mined]:
    genesis, mined = mine_block(0, GENESIS_PREV, GENESIS_DATA, difficulty, progress)
    return Chain(difficulty, (genesis,)), mined


def append(
    chain: Chain, data: Sequence[str], progress: Progress | None = None
) -> tuple[Chain, Mined]:
    index = len(chain.blocks)
    block, mined = mine_block(index, chain.last.hash, data, chain.difficulty, progress)
    return replace(chain, blocks=(*chain.blocks, block)), mined


def rehash(
    chain: Chain, start: int, to_end: bool, progress: Progress | None = None
) -> tuple[Chain, list[Mined]]:
    """#start を、いまのデータで作り直す（難しさがあれば掘り直す）。to_end なら後ろもつなぎ直す。

    書きかえたあとで、ばれないようにごまかす人のまねをするためのもの。
    """
    blocks = list(chain.blocks)
    stop = len(blocks) if to_end else start + 1
    results = []
    for i in range(start, stop):
        prev = GENESIS_PREV if i == 0 else blocks[i - 1].hash
        blocks[i], mined = mine_block(i, prev, blocks[i].data, chain.difficulty, progress)
        results.append(mined)
    return replace(chain, blocks=tuple(blocks)), results


def problems(chain: Chain) -> list[str | None]:
    """ブロックごとに、正しくない理由を返す。正しいブロックは None。

    前のブロックが正しくなければ、そのブロックも信用できない。
    だから 1 つ崩れると、後ろが全部崩れる。
    """
    results: list[str | None] = []
    for i, block in enumerate(chain.blocks):
        reason = _block_problem(chain, i, block)
        if reason is None and results and results[-1] is not None:
            reason = "前のブロックが正しくないので、信用できません"
        results.append(reason)
    return results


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


def is_valid(chain: Chain) -> bool:
    return all(reason is None for reason in problems(chain))


def to_json(chain: Chain) -> str:
    blocks = [asdict(block) for block in chain.blocks]
    text = json.dumps(
        {"difficulty": chain.difficulty, "blocks": blocks}, ensure_ascii=False, indent=2
    )
    return text + "\n"


def from_json(text: str) -> Chain:
    """JSON の文字をチェーンにする。形がおかしければ、理由を書いた ValueError を出す。"""
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"JSON の書き方がちがいます（{error.lineno} 行目）") from None
    if not isinstance(raw, dict) or not isinstance(raw.get("blocks"), list) or not raw["blocks"]:
        raise ValueError("difficulty と、ブロックが 1 つ以上入った blocks が要ります")
    difficulty = raw.get("difficulty")
    if type(difficulty) is not int or not 0 <= difficulty <= 64:
        raise ValueError("difficulty は 0〜64 の整数にします")
    blocks = tuple(_block_from(item, n) for n, item in enumerate(raw["blocks"]))
    return Chain(difficulty, blocks)


_FIELDS = {"index": int, "prev": str, "merkle": str, "nonce": int, "hash": str}


def _block_from(item: object, n: int) -> Block:
    if not isinstance(item, dict):
        raise ValueError(f"blocks の {n} 番目が、ブロックの形ではありません")
    for key, kind in _FIELDS.items():
        if type(item.get(key)) is not kind:
            raise ValueError(f"blocks の {n} 番目に、{key} が無いか、形がちがいます")
    data = item.get("data")
    if not isinstance(data, list) or not all(isinstance(entry, str) for entry in data):
        raise ValueError(f"blocks の {n} 番目の data は、文字の並びにします")
    return Block(
        item["index"], item["prev"], item["merkle"], item["nonce"], item["hash"], tuple(data)
    )


def load(path: Path) -> Chain:
    return from_json(path.read_text(encoding="utf-8"))


def save(chain: Chain, path: Path) -> None:
    """途中で止まっても半端なファイルが残らないよう、別の名前で書いてから置きかえる。"""
    temp = path.with_name(f".{path.name}.tmp")
    temp.write_text(to_json(chain), encoding="utf-8")
    os.replace(temp, path)
