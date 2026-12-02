"""Project paths and the solution template."""

from pathlib import Path

SOLUTION_TEMPLATE = '''"""Advent of Code {year} - Day {day}."""


def solve_1(puzzle_input: str) -> int | str | None:
    lines = puzzle_input.splitlines()
    return None


def solve_2(puzzle_input: str) -> int | str | None:
    lines = puzzle_input.splitlines()
    return None
'''


def format_day_name(day: int) -> str:
    return f"day_{day:02d}"


def puzzle_directory_path(project_root: Path, day: int) -> Path:
    day_name = format_day_name(day)
    return project_root / "puzzles" / day_name


def solution_file_path(project_root: Path, day: int) -> Path:
    day_name = format_day_name(day)
    return project_root / "solutions" / f"{day_name}.py"


def render_solution_template(year: int, day: int) -> str:
    return SOLUTION_TEMPLATE.format(year=year, day=day)


def create_solution_file(project_root: Path, year: int, day: int) -> tuple[Path, bool]:
    """Write the solution template unless the file exists. Returns (path, was_created)."""
    solution_path = solution_file_path(project_root, day)
    if solution_path.exists():
        return solution_path, False
    solution_path.parent.mkdir(parents=True, exist_ok=True)
    package_marker_path = solution_path.parent / "__init__.py"
    package_marker_path.touch(exist_ok=True)
    solution_text = render_solution_template(year, day)
    solution_path.write_text(solution_text)
    return solution_path, True
