"""進み具合。学ぶ人ごとに .lab/progress.json に残す（git には入れない）。"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from labcli.catalog import ROOT


def state_dir() -> Path:
    return Path(os.environ.get("LAB_STATE_DIR", ROOT / ".lab"))


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


@dataclass
class Progress:
    path: Path
    started: dict[str, str] = field(default_factory=dict)
    cleared: dict[str, str] = field(default_factory=dict)
    hints: dict[str, int] = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path | None = None) -> Progress:
        path = path or state_dir() / "progress.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return cls(path)
        except (OSError, json.JSONDecodeError):
            # 壊れた記録で lab が動かなくなるより、記録を作り直すほうがよい
            broken = path.with_suffix(".broken.json")
            path.replace(broken)
            return cls(path)
        return cls(
            path,
            started=dict(data.get("started", {})),
            cleared=dict(data.get("cleared", {})),
            hints={k: int(v) for k, v in data.get("hints", {}).items()},
        )

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {"started": self.started, "cleared": self.cleared, "hints": self.hints}
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp.replace(self.path)

    def start(self, mission_id: str) -> None:
        self.started[mission_id] = _now()

    def clear(self, mission_id: str) -> bool:
        """初めてクリアしたときだけ True を返す。"""
        first = mission_id not in self.cleared
        self.cleared.setdefault(mission_id, _now())
        return first

    def next_hint(self, mission_id: str, count: int) -> int:
        """次に見せるヒントの番号（0 から）。最後まで見たら最後のヒントを返し続ける。"""
        shown = self.hints.get(mission_id, 0)
        self.hints[mission_id] = min(shown + 1, count)
        return min(shown, count - 1)
