"""教材の形を確かめる。

GitHub の画面とサイトの両方で読めるか、図・ミッション・遊べる図がそろっているか。

使い方: uv run python scripts/check_docs.py
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lab"))

from labcli import catalog as catalog_module  # noqa: E402

DOCS = ROOT / "docs"
COURSES = ["linux", "network", "ai", "physical-ai", "iot", "blockchain"]
SVG_NS = "{http://www.w3.org/2000/svg}"
# サイト（MkDocs）でしか読めない書き方。GitHub の画面では、ただの文字になってしまう
SITE_ONLY = re.compile(r"^\s*(!!!|\?\?\?\+?|===)\s")
# 「#2 の…」のように # の直後に空白が無い行は、サイトでは見出しになるが、GitHub ではならない
TIGHT_HEADING = re.compile(r"^#{1,6}[^#\s]")
# 表の中の \| は、GitHub では | と出るが、サイトでは \| と逆スラッシュつきで出る
TABLE_PIPE = re.compile(r"^\s*\|.*\\\|")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
LAB_START = re.compile(r"lab start ([a-z-]+-(?:\d{2}|boss))")
MAX_SVG_BYTES = 200_000


def is_lesson(page: Path) -> bool:
    return bool(re.match(r"^\d{2}-.+\.md$", page.name)) or page.name == "boss.md"


def check_page(page: Path, problems: list[str]) -> None:
    text = page.read_text(encoding="utf-8")
    where = page.relative_to(ROOT)
    lines = text.splitlines()
    in_fence = False
    for number, line in enumerate(lines, start=1):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if not in_fence and SITE_ONLY.match(line):
            problems.append(
                f"{where}:{number}: GitHub で読めない書き方です（> [!NOTE] や <details> を使う）"
            )
        if not in_fence and TIGHT_HEADING.match(line):
            problems.append(f"{where}:{number}: 行の頭の # のあとに空白を入れてください")
        if not in_fence and TABLE_PIPE.match(line):
            problems.append(
                f"{where}:{number}: 表の中の \\| はサイトで \\| と出ます。"
                "<code>&#124;</code> と書いてください"
            )
    if "準備中" in text:
        problems.append(f"{where}: 「準備中」のままです")
    body = lines
    if lines and lines[0] == "---" and "---" in lines[1:]:
        body = lines[lines.index("---", 1) + 1 :]
    first = next((line for line in body if line.strip()), "")
    if not first.startswith("# "):
        problems.append(f"{where}: 最初の行を「# 題名」にしてください")
    for alt, src in IMAGE.findall(text):
        if src.startswith("http"):
            continue
        if not alt.strip():
            problems.append(f"{where}: 図 {src} に説明（![ここ](…)）を書いてください")
        if not (page.parent / src).resolve().is_file():
            problems.append(f"{where}: 図 {src} がありません")
    if is_lesson(page):
        has_diagram = "```mermaid" in text or any(
            src.endswith(".svg") for _, src in IMAGE.findall(text)
        )
        if not has_diagram:
            problems.append(f"{where}: 図（SVG か Mermaid）が 1 つもありません")


def check_svg(svg: Path, problems: list[str]) -> None:
    where = svg.relative_to(ROOT)
    if svg.stat().st_size > MAX_SVG_BYTES:
        problems.append(f"{where}: {MAX_SVG_BYTES // 1000}KB を超えています")
    try:
        root = ET.parse(svg).getroot()
    except ET.ParseError as error:
        problems.append(f"{where}: SVG として読めません（{error}）")
        return
    if root.find(f"{SVG_NS}title") is None:
        problems.append(f"{where}: <title> が無いと、読み上げで内容が伝わりません")
    if not root.get("viewBox"):
        problems.append(f"{where}: viewBox がありません")
    for element in root.iter():
        tag = element.tag.removeprefix(SVG_NS)
        if tag == "script":
            problems.append(f"{where}: <script> は GitHub で動きません")
        href = element.get("href") or element.get("{http://www.w3.org/1999/xlink}href") or ""
        if href.startswith("http"):
            problems.append(f"{where}: 外のファイル {href} を読んでいます（GitHub では出ません）")


def check_course(course: str, catalog: catalog_module.Catalog, problems: list[str]) -> None:
    folder = DOCS / course
    missions = {m.id: m for m in catalog.missions_of(course)}
    mentioned: set[str] = set()
    for page in sorted(folder.glob("*.md")):
        text = page.read_text(encoding="utf-8")
        for mission_id in LAB_START.findall(text):
            mentioned.add(mission_id)
            mission = missions.get(mission_id)
            if mission is None:
                problems.append(f"{page.relative_to(ROOT)}: ミッション {mission_id} がありません")
            elif mission.lesson != f"{course}/{page.name}":
                problems.append(
                    f"labs/{course}/missions/{mission.slot}/mission.toml: lesson が "
                    f"{mission.lesson} ですが、{course}/{page.name} で始めています"
                )
    for mission_id in sorted(set(missions) - mentioned):
        problems.append(
            f"ミッション {mission_id} を始める教材がありません（lab start {mission_id}）"
        )
    playground = folder / "playground.md"
    if playground.is_file():
        text = playground.read_text(encoding="utf-8")
        if f'data-playground="{course}"' not in text:
            problems.append(
                f'{playground.relative_to(ROOT)}: data-playground="{course}" がありません'
            )
        if not (DOCS / "assets" / "playgrounds" / f"{course}.js").is_file():
            problems.append(f"docs/assets/playgrounds/{course}.js がありません")


def main(argv: list[str]) -> int:
    courses = argv or COURSES
    problems: list[str] = []
    try:
        catalog = catalog_module.load(ROOT)
    except catalog_module.CatalogError as error:
        problems += error.problems
        catalog = None
    pages = [DOCS / "index.md", DOCS / "start.md"] if not argv else []
    for course in courses:
        # 入口がまだ仮置きのコースは、ページを書いている途中なので確かめない
        if "準備中" in (DOCS / course / "README.md").read_text(encoding="utf-8"):
            print(f"⏳ {course} は準備中なので、確かめません")
            continue
        pages += sorted((DOCS / course).glob("*.md"))
        for svg in sorted((DOCS / course).rglob("*.svg")):
            check_svg(svg, problems)
        if catalog:
            check_course(course, catalog, problems)
    for svg in sorted((DOCS / "assets").rglob("*.svg")) if not argv else []:
        check_svg(svg, problems)
    for page in pages:
        check_page(page, problems)
    if problems:
        print("\n".join(f"❌ {problem}" for problem in problems))
        print(f"\n{len(problems)} 個の直すところがあります")
        return 1
    print(f"✅ 教材の形はそろっています（{len(pages)} ページ）")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
