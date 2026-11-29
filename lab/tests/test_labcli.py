import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
from labcli import catalog, doctest
from labcli.progress import Progress

REPO = Path(__file__).resolve().parents[2]


def make_repo(tmp_path: Path, mission_toml: str, lesson: str = "linux/01-shell.md") -> Path:
    (tmp_path / "labs").mkdir()
    (tmp_path / "labs" / "courses.toml").write_text(
        'site = "https://example.com/lab/"\n'
        '[[courses]]\nid = "linux"\ntitle = "Linux"\nemoji = "🐧"\n',
        encoding="utf-8",
    )
    mission = tmp_path / "labs" / "linux" / "missions" / "01"
    mission.mkdir(parents=True)
    (mission / "mission.toml").write_text(mission_toml, encoding="utf-8")
    (mission / "check.sh").write_text("exit 0\n")
    (mission / "solve.sh").write_text("exit 0\n")
    (tmp_path / "docs" / "linux").mkdir(parents=True)
    (tmp_path / "docs" / lesson).write_text("# 01\n", encoding="utf-8")
    return tmp_path


GOOD = textwrap.dedent(
    """\
    title = "宝さがし"
    goal = "宝を運ぶ"
    lesson = "linux/01-shell.md"
    hints = ["一つ目", "二つ目"]
    """
)


def test_repository_catalog_is_valid():
    loaded = catalog.load(REPO)
    assert [course.id for course in loaded.courses][:2] == ["linux", "network"]
    assert loaded.find("linux-01") is not None


def test_mission_is_found_by_loose_id(tmp_path):
    loaded = catalog.load(make_repo(tmp_path, GOOD))
    for text in ("linux-01", "linux-1", "Linux01", " linux-01 "):
        assert loaded.find(text).id == "linux-01"
    assert loaded.find("linux-02") is None


def test_lesson_url_drops_md_and_readme(tmp_path):
    loaded = catalog.load(make_repo(tmp_path, GOOD))
    mission = loaded.find("linux-01")
    assert loaded.lesson_url(mission) == "https://example.com/lab/linux/01-shell/"


def test_broken_mission_lists_every_problem(tmp_path):
    repo = make_repo(tmp_path, 'title = ""\nlesson = "linux/none.md"\nhints = []\n')
    (repo / "labs" / "linux" / "missions" / "01" / "solve.sh").unlink()
    with pytest.raises(catalog.CatalogError) as error:
        catalog.load(repo)
    text = "\n".join(error.value.problems)
    for expected in ("title", "goal", "hints", "docs/linux/none.md", "solve.sh"):
        assert expected in text


def test_hints_advance_and_stop_at_the_last(tmp_path):
    progress = Progress(tmp_path / "progress.json")
    assert [progress.next_hint("linux-01", 2) for _ in range(4)] == [0, 1, 1, 1]


def test_clear_reports_only_the_first_time_and_survives_reload(tmp_path):
    path = tmp_path / "progress.json"
    progress = Progress(path)
    assert progress.clear("linux-01") is True
    assert progress.clear("linux-01") is False
    progress.save()
    assert "linux-01" in Progress.load(path).cleared


def test_broken_progress_file_is_set_aside(tmp_path):
    path = tmp_path / "progress.json"
    path.write_text("{ 壊れている", encoding="utf-8")
    assert Progress.load(path).cleared == {}
    assert (tmp_path / "progress.broken.json").exists()


def test_extract_reads_bash_blocks_with_marks_and_indent():
    markdown = textwrap.dedent(
        """\
        # 題

        ```bash
        echo one
        ```

        ```text
        one
        ```

        <!-- doctest: skip -->
        ```bash
        top
        ```

        1. 手順

            <!-- doctest: fails -->
            ```bash
            cat /root/secret
            ```
        """
    )
    blocks = doctest.extract(markdown)
    assert [(b.code, b.mode) for b in blocks] == [
        ("echo one", "run"),
        ("top", "skip"),
        ("cat /root/secret", "fails"),
    ]
    assert blocks[0].line == 3


def write_page(tmp_path: Path, body: str) -> Path:
    page = tmp_path / "page.md"
    page.write_text(textwrap.dedent(body), encoding="utf-8")
    return page


def test_doctest_keeps_shell_state_between_blocks(tmp_path):
    page = write_page(
        tmp_path,
        f"""\
        ```bash
        cd {tmp_path}
        name=lab
        ```

        ```bash
        test "$PWD" = "{tmp_path}" && test "$name" = lab
        ```
        """,
    )
    assert doctest.run(page)


def test_doctest_fails_on_a_broken_command(tmp_path):
    page = write_page(tmp_path, "```bash\nfalse\necho ここまで来ない\n```\n")
    assert not doctest.run(page)


def test_doctest_expects_marked_blocks_to_fail(tmp_path):
    good = write_page(tmp_path, "<!-- doctest: fails -->\n```bash\nfalse\n```\n")
    assert doctest.run(good)
    bad = write_page(tmp_path, "<!-- doctest: fails -->\n```bash\ntrue\n```\n")
    assert not doctest.run(bad)


def test_doctest_stops_a_block_that_hangs(tmp_path):
    page = write_page(tmp_path, "```bash\nsleep 30\n```\n")
    assert not doctest.run(page, limit=1)


def test_doctest_passes_when_only_leftovers_it_may_not_stop_remain(tmp_path, monkeypatch):
    # sudo で裏に回したものだけが残ると、学ぶ人の権限では止められない
    def refuse(pgid, sig):
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr(doctest.os, "killpg", refuse)
    page = write_page(tmp_path, "```bash\ntrue\n```\n")
    assert doctest.run(page)


def test_cutting_the_output_short_prints_no_error():
    # 読み口を先に閉じた管に書かせて、lab list | head で途中で切られたときと同じにする
    read_end, write_end = os.pipe()
    os.close(read_end)
    result = subprocess.run(
        [sys.executable, "-m", "labcli", "list"],
        stdout=write_end,
        stderr=subprocess.PIPE,
        text=True,
        env={**os.environ, "PYTHONPATH": str(REPO / "lab"), "LAB_STATE_DIR": "/tmp/lab-pipe-test"},
        check=False,
    )
    os.close(write_end)
    assert result.stderr == ""


def test_mission_scripts_read_the_latest_python_even_within_the_same_second(tmp_path):
    # 学ぶ人が答えを直し、同じ秒のうちに lab check を打った場面をつくる
    from labcli import runner

    loaded = catalog.load(make_repo(tmp_path, GOOD))
    env = runner.environment(loaded, loaded.find("linux-01"))
    answer = tmp_path / "answer.py"
    read = [sys.executable, "-c", "import answer; print(answer.VALUE)"]
    for value in ("1", "2"):
        answer.write_text(f"VALUE = {value}\n", encoding="utf-8")
        os.utime(answer, (1_000_000_000, 1_000_000_000))
        result = subprocess.run(
            read, cwd=tmp_path, env=env, capture_output=True, text=True, check=True
        )
        assert result.stdout.strip() == value
