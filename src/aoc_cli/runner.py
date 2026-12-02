"""Load a day's solution module by file path and run its parts."""

import importlib.util
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from types import ModuleType

from aoc_cli import AocCliError
from aoc_cli.scaffold import puzzle_directory_path, solution_file_path

ALL_PARTS = (1, 2)


def load_solution_module(solution_path: Path) -> ModuleType:
    """Import the solution file fresh on every call, so edits are always picked up.

    The source is compiled directly instead of via the loader so a stale __pycache__
    entry (same size and mtime second as an edit) can never be used.
    """
    module_name = f"aoc_solution_{solution_path.stem}"
    module_spec = importlib.util.spec_from_file_location(module_name, solution_path)
    if module_spec is None:
        raise AocCliError(f"Cannot load solution file {solution_path}")
    solution_module = importlib.util.module_from_spec(module_spec)
    source_text = solution_path.read_text()
    solution_path_text = str(solution_path)
    compiled_code = compile(source_text, solution_path_text, "exec")
    exec(compiled_code, solution_module.__dict__)
    return solution_module


def read_puzzle_text(project_root: Path, day: int, use_sample: bool) -> str:
    puzzle_directory = puzzle_directory_path(project_root, day)
    file_name = "sample.txt" if use_sample else "input.txt"
    puzzle_file_path = puzzle_directory / file_name
    if not puzzle_file_path.is_file():
        raise AocCliError(f"{puzzle_file_path} not found. Run `aoc pull {day}` first.")
    raw_text = puzzle_file_path.read_text()
    return raw_text.rstrip("\n")


def format_part_result(part_number: int, solver: Callable[[str], object] | None, puzzle_text: str) -> str:
    """Run one part and describe its result. Solver exceptions propagate on purpose."""
    if solver is None:
        return f"Part {part_number}: (solve_{part_number} not defined)"
    start_seconds = time.perf_counter()
    answer = solver(puzzle_text)
    end_seconds = time.perf_counter()
    if answer is None:
        return f"Part {part_number}: (not implemented)"
    elapsed_milliseconds = (end_seconds - start_seconds) * 1000
    return f"Part {part_number}: {answer}  ({elapsed_milliseconds:.1f} ms)"


def run_day(project_root: Path, day: int, use_sample: bool = False, parts: tuple[int, ...] = ALL_PARTS) -> Iterator[str]:
    """Run the requested parts of a day's solution, yielding one line per part.

    Lines are yielded as each part finishes, so part 1 is shown even if part 2 raises.
    """
    solution_path = solution_file_path(project_root, day)
    if not solution_path.is_file():
        raise AocCliError(f"{solution_path} not found. Run `aoc pull {day}` first.")
    puzzle_text = read_puzzle_text(project_root, day, use_sample)
    solution_module = load_solution_module(solution_path)
    for part_number in parts:
        solver = getattr(solution_module, f"solve_{part_number}", None)
        yield format_part_result(part_number, solver, puzzle_text)
