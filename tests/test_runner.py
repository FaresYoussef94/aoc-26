import re
from pathlib import Path

import pytest

from aoc_cli import AocCliError
from aoc_cli.runner import run_day
from aoc_cli.scaffold import render_solution_template

TWO_PART_SOLUTION = '''
def solve_1(puzzle_input: str) -> int:
    lines = puzzle_input.splitlines()
    return len(lines)


def solve_2(puzzle_input: str) -> str:
    return repr(puzzle_input)
'''

PART_ONE_ONLY_SOLUTION = '''
def solve_1(puzzle_input: str) -> None:
    return None
'''


def write_fake_project(project_root: Path, solution_source: str) -> None:
    solutions_directory = project_root / "solutions"
    solutions_directory.mkdir()
    solution_path = solutions_directory / "day_01.py"
    solution_path.write_text(solution_source)
    puzzle_directory = project_root / "puzzles" / "day_01"
    puzzle_directory.mkdir(parents=True)
    input_path = puzzle_directory / "input.txt"
    input_path.write_text("  a\nb\nc\n\n")
    sample_path = puzzle_directory / "sample.txt"
    sample_path.write_text("x\n")


def collect_output_lines(project_root: Path, use_sample: bool = False, parts: tuple[int, ...] = (1, 2)) -> list[str]:
    output_line_iterator = run_day(project_root, 1, use_sample=use_sample, parts=parts)
    return list(output_line_iterator)


def strip_timing(output_line: str) -> str:
    return re.sub(r"  \(\d+\.\d ms\)$", "", output_line)


def test_run_day_runs_both_parts_on_input(tmp_path: Path) -> None:
    write_fake_project(tmp_path, TWO_PART_SOLUTION)
    output_lines = collect_output_lines(tmp_path)
    assert re.fullmatch(r"Part 1: 3  \(\d+\.\d ms\)", output_lines[0])
    stripped_lines = [strip_timing(output_line) for output_line in output_lines]
    # Only trailing newlines are stripped; leading whitespace is kept.
    assert stripped_lines == ["Part 1: 3", "Part 2: '  a\\nb\\nc'"]


def test_run_day_sample_uses_sample_file(tmp_path: Path) -> None:
    write_fake_project(tmp_path, TWO_PART_SOLUTION)
    output_lines = collect_output_lines(tmp_path, use_sample=True)
    stripped_lines = [strip_timing(output_line) for output_line in output_lines]
    assert stripped_lines == ["Part 1: 1", "Part 2: 'x'"]


def test_run_day_single_part(tmp_path: Path) -> None:
    write_fake_project(tmp_path, TWO_PART_SOLUTION)
    output_lines = collect_output_lines(tmp_path, parts=(2,))
    stripped_lines = [strip_timing(output_line) for output_line in output_lines]
    assert stripped_lines == ["Part 2: '  a\\nb\\nc'"]


def test_run_day_handles_none_and_missing_solve_2(tmp_path: Path) -> None:
    write_fake_project(tmp_path, PART_ONE_ONLY_SOLUTION)
    output_lines = collect_output_lines(tmp_path)
    assert output_lines == ["Part 1: (not implemented)", "Part 2: (solve_2 not defined)"]


def test_run_day_fresh_template_reports_both_parts_not_implemented(tmp_path: Path) -> None:
    template_text = render_solution_template(2026, 1)
    write_fake_project(tmp_path, template_text)
    output_lines = collect_output_lines(tmp_path)
    assert output_lines == ["Part 1: (not implemented)", "Part 2: (not implemented)"]


def test_run_day_reloads_edited_solution(tmp_path: Path) -> None:
    write_fake_project(tmp_path, PART_ONE_ONLY_SOLUTION)
    first_output_lines = collect_output_lines(tmp_path)
    solution_path = tmp_path / "solutions" / "day_01.py"
    solution_path.write_text(TWO_PART_SOLUTION)
    second_output_lines = collect_output_lines(tmp_path)
    assert first_output_lines[0] == "Part 1: (not implemented)"
    assert second_output_lines[0].startswith("Part 1: 3")


def test_run_day_missing_input_suggests_pull(tmp_path: Path) -> None:
    write_fake_project(tmp_path, TWO_PART_SOLUTION)
    input_path = tmp_path / "puzzles" / "day_01" / "input.txt"
    input_path.unlink()
    with pytest.raises(AocCliError, match="aoc pull 1"):
        collect_output_lines(tmp_path)


def test_run_day_solution_exception_propagates(tmp_path: Path) -> None:
    failing_solution = "def solve_1(puzzle_input: str) -> int:\n    raise ValueError('boom')\n"
    write_fake_project(tmp_path, failing_solution)
    with pytest.raises(ValueError, match="boom"):
        collect_output_lines(tmp_path)
