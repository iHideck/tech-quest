"""フィジカルAI のシミュレーターが共通で使う道具。学ぶ人のコードの読み込みと、端末のグラフ。"""

from __future__ import annotations

import sys
import traceback
import types
from contextlib import contextmanager
from pathlib import Path


def load(path: str, *names: str) -> list:
    """学ぶ人のファイルを読み込み、names の関数やクラスを並べて返す。"""
    file = Path(path).expanduser().resolve()
    if not file.is_file():
        raise SystemExit(f"❌ {path} が見つかりません")
    module = types.ModuleType(f"learner_{file.stem}")
    module.__file__ = str(file)
    # import を使うと、同じ秒に同じ大きさで書きかえたとき、古い .pyc が使われてしまう
    with blame(file):
        exec(compile(file.read_text(encoding="utf-8"), str(file), "exec"), module.__dict__)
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
    xticks: list[float] | None = None,
    size: tuple[int, int] = (72, 20),
) -> None:
    """端末に線のグラフを描く。series は (x, y, 印, 名前, 線でつなぐか) の並び。"""
    import plotext as plt

    figure = plt.figure
    for xs, ys, marker, _label, lines in series:
        signal = figure.signal(xs, ys, marker=marker)
        if lines:
            signal.lines()
        figure.draw(signal)
    figure.plot_size(*size)
    figure.title(title)
    figure.label(xlabel, axis="x")
    if ylim:
        figure.ruler("y").lim(*ylim)
    if xticks:
        figure.ruler("x").ticks(xticks)
    figure.show(colorless=not sys.stdout.isatty())
    print("　".join(f"{marker} {label}" for _, _, marker, label, _ in series))
