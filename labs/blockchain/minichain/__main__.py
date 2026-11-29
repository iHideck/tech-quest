"""minichain のコマンド。python3 -m minichain <サブコマンド> で動く。"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import NoReturn

from minichain import chain as mc
from minichain import node

USAGE = """\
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
"""


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        die(f"打ち方がちがいます（{message}）。使い方は python3 -m minichain で見られます")


def die(message: str) -> NoReturn:
    print(f"❌ {message}", file=sys.stderr)
    sys.exit(2)


def difficulty(text: str) -> int:
    if not text.isdigit() or int(text) > 64:
        raise argparse.ArgumentTypeError("難しさは 0〜64 の整数にします")
    return int(text)


def rule(level: int) -> str:
    return "条件なし" if level == 0 else f"ハッシュの頭に 0 が {level} 個"


def label(data: Sequence[str]) -> str:
    text = " / ".join(data)
    return text if len(text) <= 40 else text[:39] + "…"


def show_progress(tries: int) -> None:
    print(f"\r   {tries:,} 回 試しました…", end="", file=sys.stderr, flush=True)


def progress() -> mc.Progress | None:
    return show_progress if sys.stderr.isatty() else None


def clear_progress() -> None:
    if sys.stderr.isatty():
        print("\r\033[K", end="", file=sys.stderr, flush=True)


def read(path: Path) -> mc.Chain:
    try:
        return mc.load(path)
    except FileNotFoundError:
        die(f"{path} がありません。先に python3 -m minichain new {path} で作ります")
    except ValueError as error:
        die(f"{path} を、チェーンとして読めません。{error}")


def report(mined: mc.Mined, level: int, indent: str = "   ") -> None:
    if level:
        print(f"{indent}ナンス {mined.nonce}（{mined.tries:,} 回 試して {mined.seconds:.2f} 秒）")
    print(f"{indent}ハッシュ {mined.hash}")


def cmd_new(args: argparse.Namespace) -> int:
    chain, mined = mc.new_chain(args.difficulty, progress())
    clear_progress()
    mc.save(chain, args.file)
    print(f"✅ {args.file} を作りました（難しさ {chain.difficulty}、{rule(chain.difficulty)}）")
    print(f"   #0 {label(chain.last.data)}")
    report(mined, chain.difficulty)
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    chain, mined = mc.append(read(args.file), args.data, progress())
    clear_progress()
    mc.save(chain, args.file)
    verb = "掘って、つなぎました" if chain.difficulty else "つなぎました"
    print(f"✅ #{chain.last.index} を{verb}（{label(chain.last.data)}）")
    report(mined, chain.difficulty)
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    chain = read(args.file)
    level = chain.difficulty
    print(f"{args.file}  難しさ {level}（{rule(level)}）  ブロック {len(chain.blocks)} 個\n")
    for block in chain.blocks:
        print(
            f"#{block.index}  前のハッシュ {mc.short(block.prev)}  "
            f"ハッシュ {mc.short(block.hash)}  ナンス {block.nonce}"
        )
        for item in block.data:
            print(f"    {item}")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    chain = read(args.file)
    reasons = mc.problems(chain)
    for i, (block, reason) in enumerate(zip(chain.blocks, reasons, strict=True)):
        if reason is None:
            print(f"#{i} ✅ {mc.short(block.hash)}  {label(block.data)}")
        else:
            print(f"#{i} ❌ {reason}")
    broken = [i for i, reason in enumerate(reasons) if reason]
    if not broken:
        print(f"✅ {len(reasons)} 個のブロックが、すべて正しくつながっています")
        return 0
    print(f"❌ {len(reasons)} 個のうち、#{broken[0]} から後ろの {len(broken)} 個が正しくありません")
    return 1


def cmd_rehash(args: argparse.Namespace) -> int:
    chain = read(args.file)
    if not 0 <= args.index < len(chain.blocks):
        die(f"#{args.index} はありません（#0〜#{len(chain.blocks) - 1}）")
    rebuilt, results = mc.rehash(chain, args.index, args.to_end, progress())
    clear_progress()
    mc.save(rebuilt, args.file)
    verb = "掘り直しました" if chain.difficulty else "作り直しました"
    for i, mined in enumerate(results, start=args.index):
        cost = f"（{mined.tries:,} 回、{mined.seconds:.2f} 秒）" if chain.difficulty else ""
        print(f"✅ #{i} を{verb}  ハッシュ {mc.short(mined.hash)}{cost}")
    if chain.difficulty and len(results) > 1:
        tries = sum(mined.tries for mined in results)
        seconds = sum(mined.seconds for mined in results)
        print(f"   合計 {len(results)} 個、{tries:,} 回、{seconds:.2f} 秒")
    return 0


def cmd_merkle(args: argparse.Namespace) -> int:
    levels = mc.merkle_levels(args.data)
    for digest, item in zip(levels[0], args.data, strict=True):
        print(f"葉    {digest[:8]}  {item}")
    for depth, level in enumerate(levels[1:], start=1):
        print(f"段 {depth}  " + "  ".join(digest[:8] for digest in level))
    print(f"マークルルート {levels[-1][0]}")
    return 0


def cmd_mine(args: argparse.Namespace) -> int:
    level = args.difficulty
    print(f"「{args.text}|」の後ろに付けるナンスを、0 から順に試します")
    print(f"   難しさ {level}（{rule(level)}）、平均 {16**level:,} 回で見つかります")
    mined = mc.find_nonce(f"{args.text}|", level, progress())
    clear_progress()
    print("✅ 見つかりました")
    print(f"   ナンス       {mined.nonce}")
    print(f"   ハッシュ     {mined.hash}")
    print(f"   試した回数   {mined.tries:,} 回")
    print(f"   かかった時間 {mined.seconds:.2f} 秒")
    return 0


def cmd_node(args: argparse.Namespace) -> int:
    read(args.chain)
    return node.serve(args.port, args.chain, args.peer, args.name or f"ノード {args.port}")


def build_parser() -> Parser:
    parser = Parser(prog="python3 -m minichain", add_help=False)
    commands = parser.add_subparsers(required=True)

    def command(name: str, run: object) -> argparse.ArgumentParser:
        sub = commands.add_parser(name, add_help=False)
        sub.set_defaults(run=run)
        return sub

    new = command("new", cmd_new)
    new.add_argument("file", type=Path)
    new.add_argument("--difficulty", type=difficulty, default=0)
    add = command("add", cmd_add)
    add.add_argument("file", type=Path)
    add.add_argument("data", nargs="+")
    command("show", cmd_show).add_argument("file", type=Path)
    command("verify", cmd_verify).add_argument("file", type=Path)
    rehash = command("rehash", cmd_rehash)
    rehash.add_argument("file", type=Path)
    rehash.add_argument("index", type=int)
    rehash.add_argument("--to-end", action="store_true")
    command("merkle", cmd_merkle).add_argument("data", nargs="+")
    mine = command("mine", cmd_mine)
    mine.add_argument("text")
    mine.add_argument("--difficulty", type=difficulty, default=4)
    serve = command("node", cmd_node)
    serve.add_argument("--port", type=int, required=True)
    serve.add_argument("--chain", type=Path, required=True)
    serve.add_argument("--peer", action="append", default=[])
    serve.add_argument("--name")
    return parser


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(USAGE, end="")
        return 0
    args = build_parser().parse_args(argv)
    try:
        return args.run(args)
    except KeyboardInterrupt:
        clear_progress()
        print("止めました", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
