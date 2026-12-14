import re
from pathlib import Path

import pytest

from aoc_cli import AocCliError
from aoc_cli.results import (
    RESULTS_END_MARKER,
    RESULTS_START_MARKER,
    collect_day_results,
    format_duration,
    render_results_markdown,
    update_readme_results,
)

FINISHED_SOLUTION = """
def solve_1(puzzle_input: str) -> int:
    return 7


def solve_2(puzzle_input: str) -> str:
    return "a|b"
"""

HALF_DONE_SOLUTION = """
def solve_1(puzzle_input: str) -> int:
    return 3


def solve_2(puzzle_input: str) -> None:
    return None
"""

FAILING_SOLUTION = """
def solve_1(puzzle_input: str) -> int:
    raise ValueError("boom")
"""


def write_day(project_root: Path, day: int, solution_source: str, write_input: bool = True) -> None:
    solutions_directory = project_root / "solutions"
    solutions_directory.mkdir(exist_ok=True)
    solution_path = solutions_directory / f"day_{day:02d}.py"
    solution_path.write_text(solution_source)
    if write_input:
        puzzle_directory = project_root / "puzzles" / f"day_{day:02d}"
        puzzle_directory.mkdir(parents=True)
        input_path = puzzle_directory / "input.txt"
        input_path.write_text("x\n")


def test_render_marks_unfinished_parts(tmp_path: Path) -> None:
    write_day(tmp_path, 1, FINISHED_SOLUTION)
    write_day(tmp_path, 2, HALF_DONE_SOLUTION)
    write_day(tmp_path, 3, FAILING_SOLUTION)
    write_day(tmp_path, 4, FINISHED_SOLUTION, write_input=False)
    day_results = collect_day_results(tmp_path, range(1, 6))
    results_markdown = render_results_markdown(tmp_path, day_results)
    timeless_markdown = re.sub(r"`[0-9.]+(ns|µs|ms|s)`|Total: [0-9.]+(ns|µs|ms|s)", "TIME", results_markdown)
    assert timeless_markdown == "\n".join(
        [
            "Done: 3 of 10 parts.",
            "",
            "| Day | Part 1 | Part 2 |",
            "| :---: | :---: | :---: |",
            "| [Day 1](./solutions/day_01.py) | TIME | TIME |",
            "| [Day 2](./solutions/day_02.py) | TIME | ❌ not done |",
            "| [Day 3](./solutions/day_03.py) | ❌ error | ❌ not done |",
            "| [Day 4](./solutions/day_04.py) | ❌ no input.txt | ❌ no input.txt |",
            "| Day 5 | ❌ not done | ❌ not done |",
            "",
            "**TIME**",
        ]
    )


@pytest.mark.parametrize(
    ("elapsed_seconds", "expected_text"),
    [(1.66e-7, "166.0ns"), (4.2e-5, "42.0µs"), (0.0032, "3.2ms"), (1.5, "1.5s")],
)
def test_format_duration_picks_unit(elapsed_seconds: float, expected_text: str) -> None:
    assert format_duration(elapsed_seconds) == expected_text


def test_update_readme_replaces_only_marked_section(tmp_path: Path) -> None:
    readme_path = tmp_path / "README.md"
    readme_path.write_text(f"# Title\n\n{RESULTS_START_MARKER}\nold table\n{RESULTS_END_MARKER}\n\n## Setup\n")
    first_was_changed = update_readme_results(readme_path, "new table")
    second_was_changed = update_readme_results(readme_path, "new table")
    readme_text = readme_path.read_text()
    assert readme_text == f"# Title\n\n{RESULTS_START_MARKER}\nnew table\n{RESULTS_END_MARKER}\n\n## Setup\n"
    assert first_was_changed is True
    assert second_was_changed is False


def test_update_readme_without_markers_fails(tmp_path: Path) -> None:
    readme_path = tmp_path / "README.md"
    readme_path.write_text("# Title\n")
    with pytest.raises(AocCliError, match="results:start"):
        update_readme_results(readme_path, "table")
