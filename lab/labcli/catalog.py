"""コースとミッションの一覧。

labs/courses.toml と、labs/<コース>/missions/<枠>/mission.toml から読む。
"""

from __future__ import annotations

import os
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(os.environ.get("LAB_ROOT", Path(__file__).resolve().parents[2]))
SLOT = re.compile(r"^(0[1-9]|boss)$")


class CatalogError(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


@dataclass(frozen=True)
class Course:
    id: str
    title: str
    emoji: str


@dataclass(frozen=True)
class Mission:
    id: str
    course: str
    slot: str
    title: str
    goal: str
    lesson: str
    workdir: str
    hints: tuple[str, ...]
    path: Path

    @property
    def is_boss(self) -> bool:
        return self.slot == "boss"

    def script(self, name: str) -> Path | None:
        path = self.path / f"{name}.sh"
        return path if path.is_file() else None


@dataclass(frozen=True)
class Catalog:
    root: Path
    site: str
    courses: tuple[Course, ...]
    missions: tuple[Mission, ...]

    def course(self, course_id: str) -> Course:
        for course in self.courses:
            if course.id == course_id:
                return course
        raise LookupError(course_id)

    def missions_of(self, course_id: str) -> list[Mission]:
        return [mission for mission in self.missions if mission.course == course_id]

    def find(self, text: str) -> Mission | None:
        wanted = normalize_id(text)
        return next((mission for mission in self.missions if mission.id == wanted), None)

    def lesson_url(self, mission: Mission) -> str:
        page = re.sub(r"(^|/)README\.md$", r"\1", mission.lesson)
        page = re.sub(r"\.md$", "/", page)
        return self.site + page


def normalize_id(text: str) -> str:
    """linux-1・Linux01・linux-boss を、linux-01・linux-boss の形にそろえる。"""
    text = text.strip().lower()
    match = re.fullmatch(r"([a-z][a-z-]*?)-?(\d{1,2}|boss)", text)
    if not match:
        return text
    course, slot = match.groups()
    return f"{course}-{slot if slot == 'boss' else slot.zfill(2)}"


def _read_toml(path: Path, problems: list[str]) -> dict:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        problems.append(f"{path}: 読めません（{error}）")
        return {}


def _text(data: dict, key: str, where: Path, problems: list[str], required: bool = True) -> str:
    value = data.get(key, "")
    if not isinstance(value, str) or (required and not value.strip()):
        problems.append(f"{where}: {key} を文字で書いてください")
        return ""
    return value.strip()


def _slot_order(slot: str) -> tuple[int, str]:
    return (1, slot) if slot == "boss" else (0, slot)


def load(root: Path = ROOT) -> Catalog:
    problems: list[str] = []
    labs = root / "labs"
    index = _read_toml(labs / "courses.toml", problems)
    site = index.get("site", "")
    if not isinstance(site, str) or not site.endswith("/"):
        problems.append("labs/courses.toml: site は / で終わる URL にしてください")

    courses = []
    for entry in index.get("courses", []):
        where = labs / "courses.toml"
        courses.append(
            Course(
                id=_text(entry, "id", where, problems),
                title=_text(entry, "title", where, problems),
                emoji=_text(entry, "emoji", where, problems),
            )
        )

    missions = []
    for course in courses:
        base = labs / course.id / "missions"
        slots = sorted((p for p in base.glob("*") if p.is_dir()), key=lambda p: _slot_order(p.name))
        for slot_dir in slots:
            where = slot_dir / "mission.toml"
            if not SLOT.match(slot_dir.name):
                problems.append(f"{slot_dir}: フォルダの名前は 01〜09 か boss にしてください")
                continue
            data = _read_toml(where, problems)
            hints = data.get("hints", [])
            if not (isinstance(hints, list) and hints and all(isinstance(h, str) for h in hints)):
                problems.append(f"{where}: hints を 1 つ以上の文字の並びで書いてください")
                hints = []
            lesson = _text(data, "lesson", where, problems)
            if lesson and not (root / "docs" / lesson).is_file():
                problems.append(f"{where}: lesson の docs/{lesson} がありません")
            for name in ("check", "solve"):
                if not (slot_dir / f"{name}.sh").is_file():
                    problems.append(f"{slot_dir}: {name}.sh がありません")
            missions.append(
                Mission(
                    id=f"{course.id}-{slot_dir.name}",
                    course=course.id,
                    slot=slot_dir.name,
                    title=_text(data, "title", where, problems),
                    goal=_text(data, "goal", where, problems),
                    lesson=lesson,
                    workdir=_text(data, "workdir", where, problems, required=False),
                    hints=tuple(h.strip() for h in hints),
                    path=slot_dir,
                )
            )

    if problems:
        raise CatalogError(problems)
    return Catalog(root=root, site=site, courses=tuple(courses), missions=tuple(missions))
