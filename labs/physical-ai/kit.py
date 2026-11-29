"""フィジカルAI のシミュレーターが共通で使う道具。学ぶ人のコードの読み込みと、端末のグラフ。"""

from __future__ import annotations

import importlib.util
import sys
import traceback
from contextlib import contextmanager
from pathlib import Path


def load(path: str, *names: str) -> list:
    """学ぶ人のファイルを読み込み、names の関数やクラスを並べて返す。"""
    file = Path(path).expanduser().resolve()
    if not file.is_file():
        raise SystemExit(f"❌ {path} が見つかりません")
    spec = importlib.util.spec_from_file_location(f"learner_{file.stem}", file)
    module = importlib.util.module_from_spec(spec)
    with blame(file):
        spec.loader.exec_module(module)
    missing = [name for name in names if not hasattr(module, name)]
    if missing:
        raise SystemExit(f"❌ {file.name} に {'・'.join(missing)} がありません")
    return [getattr(module, name) for name in names]


@contextmanager
def blame(path: str | Path):
    """中で起きたエラーを、学ぶ人のファイルの何行目かが分かる 1 行にして終わる。"""
    file = Path(path).expanduser().resolve()
    try:
        yield
    except KeyboardInterrupt:
        raise SystemExit("\n⏹ 止めました") from None
    except Exception as error:
        frames = traceback.extract_tb(error.__traceback__)
        lines = [frame.lineno for frame in frames if Path(frame.filename) == file]
        if isinstance(error, SyntaxError) and error.filename and Path(error.filename) == file:
            lines.append(error.lineno)
        where = f"の {lines[-1]} 行目" if lines else ""
        message = f"{type(error).__name__}: {error}"
        raise SystemExit(f"❌ {file.name} {where}でエラーが起きました。{message}") from None


def chart(
    title: str,
    series: list[tuple[list[float], list[float], str, str, bool]],
    xlabel: str,
    ylim: tuple[float, float] | None = None,
    size: tuple[int, int] = (72, 20),
) -> None:
    """端末に線のグラフを描く。series は (x, y, 印, 名前, 線でつなぐか) の並び。"""
    import plotext as plt

    figure = plt.figure
    for xs, ys, marker, label, lines in series:
        signal = figure.signal(xs, ys, marker=marker).label(label)
        if lines:
            signal.lines()
        figure.draw(signal)
    figure.plot_size(*size)
    figure.title(title)
    figure.label(xlabel, axis="x")
    if ylim:
        figure.ruler("y").lim(*ylim)
    figure.show(colorless=not sys.stdout.isatty())
