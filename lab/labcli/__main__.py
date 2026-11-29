"""lab コマンド。ミッションを始め、できたかを確かめ、進み具合を見せる。"""

from __future__ import annotations

import argparse
import difflib
import os
import sys
from pathlib import Path

from labcli import catalog as catalog_module
from labcli import doctest, runner
from labcli.catalog import Catalog, CatalogError, Mission
from labcli.progress import Progress, state_dir
from labcli.term import CLEAR_BANNER, bar, paint

USAGE = """\
使い方:
  lab                 進み具合と、つぎのミッションを見る
  lab list [コース]    ミッションの一覧を見る（例: lab list linux）
  lab start <ID>      ミッションを始める（例: lab start linux-01）
  lab check <ID>      できたかを確かめる
  lab hint <ID>       ヒントを 1 つずつ見る
  lab reset <ID>      ミッションを最初からやり直す
"""


def mark(mission: Mission, progress: Progress) -> str:
    if mission.id in progress.cleared:
        return "✅"
    return "👑" if mission.is_boss else "⬜"


def next_mission(catalog: Catalog, progress: Progress, course: str | None = None) -> Mission | None:
    candidates = catalog.missions_of(course) if course else catalog.missions
    return next((m for m in candidates if m.id not in progress.cleared), None)


def resolve(catalog: Catalog, text: str) -> Mission:
    mission = catalog.find(text)
    if mission:
        return mission
    ids = [m.id for m in catalog.missions]
    close = difflib.get_close_matches(catalog_module.normalize_id(text), ids, n=3)
    hint = f"　もしかして: {'、'.join(close)}" if close else "　lab list で一覧を見られます"
    raise SystemExit(f"❓ ミッション「{text}」はありません。{hint}")


def show_overview(catalog: Catalog, progress: Progress) -> None:
    done = sum(1 for m in catalog.missions if m.id in progress.cleared)
    print(paint(f"🎮 ミッションの進み具合  {done}/{len(catalog.missions)}", "bold"))
    for course in catalog.courses:
        missions = catalog.missions_of(course.id)
        cleared = sum(1 for m in missions if m.id in progress.cleared)
        print(f"\n{course.emoji} {paint(course.title, 'bold')}")
        print(f"   {bar(cleared, len(missions))}")
    upcoming = next_mission(catalog, progress)
    if upcoming:
        print(f"\n🚩 つぎ: {paint(f'lab start {upcoming.id}', 'cyan')}　{upcoming.title}")
    else:
        print(paint("\n🏆 すべてのミッションをクリアしました。おめでとうございます！", "yellow"))
    print(f"\n{USAGE}")


def show_list(catalog: Catalog, progress: Progress, course_id: str | None) -> None:
    courses = catalog.courses
    if course_id:
        try:
            courses = (catalog.course(course_id),)
        except LookupError:
            known = "、".join(c.id for c in catalog.courses)
            raise SystemExit(f"❓ コース「{course_id}」はありません。コース: {known}") from None
    for course in courses:
        print(f"\n{course.emoji} {paint(course.title, 'bold')}")
        for mission in catalog.missions_of(course.id):
            print(f"  {mark(mission, progress)} {paint(mission.id, 'cyan')}  {mission.title}")


def show_briefing(catalog: Catalog, mission: Mission) -> None:
    print(paint(f"🚩 ミッション {mission.id}「{mission.title}」", "bold"))
    print(f"   目標: {mission.goal}")
    if mission.workdir:
        print(f"   作業場所: {mission.workdir}")
    print(f"   教材: {catalog.lesson_url(mission)}")


def prepare(catalog: Catalog, mission: Mission, progress: Progress, again: bool) -> int:
    show_briefing(catalog, mission)
    result = runner.run(catalog, mission, "setup")
    if result is not None and result.returncode != 0:
        print(paint("\n⚠️  準備に失敗しました。もう一度 lab reset で試してください。", "red"))
        return 1
    progress.start(mission.id)
    progress.save()
    word = "最初の状態に戻しました" if again else "準備ができました"
    print(f"\n{word}。できたら {paint(f'lab check {mission.id}', 'cyan')}、", end="")
    print(f"困ったら {paint(f'lab hint {mission.id}', 'cyan')}")
    return 0


def check(catalog: Catalog, mission: Mission, progress: Progress) -> int:
    if mission.script("setup") and mission.id not in progress.started:
        print(
            f"まだ始めていません。先に {paint(f'lab start {mission.id}', 'cyan')} を打ってください"
        )
        return 1
    print(f"🔍 {mission.id}「{mission.title}」を確かめています…")
    result = runner.run(catalog, mission, "check")
    if result is None or result.returncode != 0:
        print(f"\nまだクリアではありません。ヒントは {paint(f'lab hint {mission.id}', 'cyan')}")
        return 1
    first = progress.clear(mission.id)
    progress.save()
    print(paint(CLEAR_BANNER, "yellow", "bold"))
    course = catalog.course(mission.course)
    missions = catalog.missions_of(course.id)
    cleared = sum(1 for m in missions if m.id in progress.cleared)
    print(f"{course.emoji} {course.title}  {bar(cleared, len(missions))}")
    if first and cleared == len(missions):
        print(paint(f"\n🏆 {course.title} のコースを制覇しました！", "yellow", "bold"))
    upcoming = next_mission(catalog, progress, course.id) or next_mission(catalog, progress)
    if upcoming:
        print(f"\n🚩 つぎ: {paint(f'lab start {upcoming.id}', 'cyan')}　{upcoming.title}")
        print(f"   教材: {catalog.lesson_url(upcoming)}")
    return 0


def hint(mission: Mission, progress: Progress) -> int:
    index = progress.next_hint(mission.id, len(mission.hints))
    progress.save()
    print(f"💡 ヒント {index + 1}/{len(mission.hints)}: {mission.hints[index]}")
    if index + 1 < len(mission.hints):
        print(paint(f"   つぎのヒントは、もう一度 lab hint {mission.id}", "dim"))
    else:
        print(paint("   ヒントはここまでです。教材の「答え」も見てみましょう", "dim"))
    return 0


def selftest(catalog: Catalog, missions: list[Mission]) -> int:
    """準備 → 解く前は失敗 → 解く → 成功、の順に動くかを確かめる（CI 用）。"""
    failed = []
    for mission in missions:
        steps = [("setup", 0), ("check", 1), ("solve", 0), ("check", 0)]
        problem = None
        for name, expected in steps:
            result = runner.run(catalog, mission, name, capture=True)
            if result is None:
                if name in ("check", "solve"):
                    problem = f"{name}.sh がありません"
                    break
                continue
            ok = result.returncode == 0 if expected == 0 else result.returncode != 0
            if not ok:
                when = "解く前" if (name, expected) == ("check", 1) else ""
                problem = f"{when}{name}.sh が終了コード {result.returncode} を返しました\n"
                problem += (result.stdout or "") + (result.stderr or "")
                break
        if problem:
            failed.append(mission.id)
            print(f"❌ {mission.id}  {problem}")
        else:
            print(f"✅ {mission.id}  準備 → 解く前は不合格 → 解く → 合格")
    print(f"\n{len(missions) - len(failed)}/{len(missions)} 個のミッションが通りました")
    return 1 if failed else 0


def welcome(catalog: Catalog, progress: Progress) -> int:
    print(paint("ようこそ！ここは、壊しても大丈夫な練習用の Linux です。", "bold"))
    print("lab コマンドで、ミッションを始めて採点できます。\n")
    show_overview(catalog, progress)
    return 0


def main(argv: list[str] | None = None) -> int:
    # 子のスクリプトの出力と順が入れかわらないよう、1 行ごとに出す
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser(prog="lab", add_help=False)
    parser.add_argument("command", nargs="?", default="overview")
    parser.add_argument("args", nargs="*")
    options = parser.parse_args(argv)
    command, args = options.command, options.args

    if command in ("help", "-h", "--help"):
        print(USAGE)
        return 0
    try:
        catalog = catalog_module.load()
    except CatalogError as error:
        print("ミッションの定義に誤りがあります:\n" + "\n".join(error.problems), file=sys.stderr)
        return 2
    if command == "validate":
        print(f"✅ コース {len(catalog.courses)} 個、ミッション {len(catalog.missions)} 個")
        return 0
    if command == "doctest":
        paths = [Path(arg) for arg in args]
        results = [doctest.run(path) for path in paths]
        return 0 if all(results) else 1
    if command == "selftest":
        missions = (
            [resolve(catalog, arg) for arg in args if "-" in arg]
            + [m for arg in args if "-" not in arg for m in catalog.missions_of(arg)]
            if args
            else list(catalog.missions)
        )
        return selftest(catalog, missions)

    progress = Progress.load(state_dir() / "progress.json")
    if command == "overview":
        show_overview(catalog, progress)
        return 0
    if command == "welcome":
        return welcome(catalog, progress)
    if command == "list":
        show_list(catalog, progress, args[0] if args else None)
        return 0
    if command in ("start", "check", "hint", "reset"):
        if len(args) != 1:
            raise SystemExit(f"ミッションの ID を 1 つ付けてください（例: lab {command} linux-01）")
        mission = resolve(catalog, args[0])
        if command == "start":
            return prepare(catalog, mission, progress, again=False)
        if command == "reset":
            return prepare(catalog, mission, progress, again=True)
        if command == "check":
            return check(catalog, mission, progress)
        return hint(mission, progress)
    print(f"❓ {command} というコマンドはありません\n\n{USAGE}")
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        # lab list | head のように、出力を途中で切られたときは、エラーを出さずに終わる
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(141)
