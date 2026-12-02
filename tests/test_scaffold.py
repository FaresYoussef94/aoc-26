from pathlib import Path

from aoc_cli.scaffold import create_solution_file


def test_create_solution_file_writes_template(tmp_path: Path) -> None:
    solution_path, was_created = create_solution_file(tmp_path, 2026, 3)
    assert was_created
    assert solution_path == tmp_path / "solutions" / "day_03.py"
    solution_text = solution_path.read_text()
    assert solution_text.startswith('"""Advent of Code 2026 - Day 3."""')
    assert "def solve_1(puzzle_input: str) -> int | str | None:" in solution_text
    assert "def solve_2(puzzle_input: str) -> int | str | None:" in solution_text
    assert solution_text.endswith("    return None\n")
    assert not solution_text.endswith("\n\n")


def test_create_solution_file_does_not_overwrite(tmp_path: Path) -> None:
    solutions_directory = tmp_path / "solutions"
    solutions_directory.mkdir()
    existing_solution_path = solutions_directory / "day_03.py"
    existing_solution_path.write_text("my work")

    solution_path, was_created = create_solution_file(tmp_path, 2026, 3)

    assert not was_created
    solution_text = solution_path.read_text()
    assert solution_text == "my work"
