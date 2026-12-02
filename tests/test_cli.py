from pathlib import Path

import pytest

from aoc_cli.cli import find_project_root, main


@pytest.mark.parametrize("day_text", ["13", "0", "abc"])
def test_invalid_day_is_rejected(day_text: str, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as raised_exit:
        main(["solve", day_text])
    assert raised_exit.value.code == 2
    captured_output = capsys.readouterr()
    assert "day must be" in captured_output.err


def test_find_project_root_walks_up(tmp_path: Path) -> None:
    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text("")
    nested_directory = tmp_path / "solutions" / "deeper"
    nested_directory.mkdir(parents=True)
    project_root = find_project_root(nested_directory)
    assert project_root == tmp_path


def test_solve_from_subdirectory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text("")
    solutions_directory = tmp_path / "solutions"
    solutions_directory.mkdir()
    solution_path = solutions_directory / "day_02.py"
    solution_path.write_text("def solve_1(puzzle_input: str) -> int:\n    return 42\n")
    puzzle_directory = tmp_path / "puzzles" / "day_02"
    puzzle_directory.mkdir(parents=True)
    sample_path = puzzle_directory / "sample.txt"
    sample_path.write_text("x\n")
    monkeypatch.chdir(solutions_directory)

    exit_code = main(["solve", "2", "--sample"])

    assert exit_code == 0
    captured_output = capsys.readouterr()
    assert "Part 1: 42" in captured_output.out
    assert "Part 2: (solve_2 not defined)" in captured_output.out


def test_missing_input_exits_with_message(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text("")
    monkeypatch.chdir(tmp_path)
    exit_code = main(["solve", "4"])
    assert exit_code == 1
    captured_output = capsys.readouterr()
    assert "aoc pull 4" in captured_output.err
