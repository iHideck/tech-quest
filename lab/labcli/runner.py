"""ミッションの setup.sh・check.sh（root で動く）と solve.sh（学ぶ人として動く）を流す。"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from labcli.catalog import Catalog, Mission

LAB_USER = os.environ.get("LAB_USER", "learner")
LAB_HOME = os.environ.get("LAB_HOME", f"/home/{LAB_USER}")
LIMITS = {"setup": 300, "check": 300, "solve": 600}


def work_dir(mission: Mission) -> str:
    workdir = mission.workdir or f"~/missions/{mission.id}"
    return LAB_HOME + workdir[1:] if workdir.startswith("~") else workdir


def environment(catalog: Catalog, mission: Mission) -> dict[str, str]:
    return {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "LANG": os.environ.get("LANG", "C.UTF-8"),
        # check.sh が学ぶ人の Python を読むとき、同じ秒に直す前の控え（.pyc）を使わない
        "PYTHONDONTWRITEBYTECODE": "1",
        "MISSION_ID": mission.id,
        "MISSION_DIR": str(mission.path),
        "WORK_DIR": work_dir(mission),
        "LAB_USER": LAB_USER,
        "LAB_HOME": LAB_HOME,
        "LAB_LIB": str(catalog.root / "lab" / "lib"),
        "LABS_DIR": str(catalog.root / "labs"),
    }


def command(name: str, script: Path, env: dict[str, str]) -> list[str]:
    assignments = [f"{key}={value}" for key, value in env.items()]
    is_root = os.geteuid() == 0
    if name == "solve":
        if is_root:
            return ["sudo", "-u", LAB_USER, "-H", "--", "env", *assignments, "bash", str(script)]
        return ["env", *assignments, f"HOME={LAB_HOME}", "bash", str(script)]
    prefix = [] if is_root else ["sudo", "--"]
    return [*prefix, "env", *assignments, "HOME=/root", "bash", str(script)]


def run(
    catalog: Catalog, mission: Mission, name: str, capture: bool = False
) -> subprocess.CompletedProcess[str] | None:
    """スクリプトが無ければ None。capture のときは出力を返し、そうでなければ画面にそのまま出す。"""
    script = mission.script(name)
    if script is None:
        return None
    try:
        return subprocess.run(
            command(name, script, environment(catalog, mission)),
            cwd=LAB_HOME if Path(LAB_HOME).is_dir() else None,
            stdin=subprocess.DEVNULL,
            capture_output=capture,
            text=True,
            timeout=LIMITS[name],
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        output = error.stdout if isinstance(error.stdout, str) else ""
        message = f"{name}.sh が {LIMITS[name]} 秒で終わりませんでした"
        return subprocess.CompletedProcess(error.cmd, 124, output + message + "\n", "")
