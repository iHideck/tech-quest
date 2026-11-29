"""端末への出し方（色・進み具合の棒）。"""

from __future__ import annotations

import os
import sys

USE_COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ

STYLES = {
    "bold": "1",
    "dim": "2",
    "red": "31",
    "green": "32",
    "yellow": "33",
    "blue": "34",
    "magenta": "35",
    "cyan": "36",
}


def paint(text: str, *styles: str) -> str:
    if not USE_COLOR or not styles:
        return text
    codes = ";".join(STYLES[style] for style in styles)
    return f"\033[{codes}m{text}\033[0m"


def bar(done: int, total: int) -> str:
    filled = paint("■" * done, "green")
    empty = paint("□" * (total - done), "dim")
    return f"{filled}{empty} {done}/{total}"


CLEAR_BANNER = r"""
  __  __ ___ ___ ___ ___ ___  _  _    ___ _    ___   _   ___ _
 |  \/  |_ _/ __/ __|_ _/ _ \| \| |  / __| |  | __| /_\ | _ \ |
 | |\/| || |\__ \__ \| | (_) | .` | | (__| |__| _| / _ \|   /_|
 |_|  |_|___|___/___/___\___/|_|\_|  \___|____|___/_/ \_\_|_(_)
"""
