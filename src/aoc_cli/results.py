"""Time every day's solution and render the timing table that README.md keeps."""

import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

from aoc_cli import AocCliError
from aoc_cli.runner import ALL_PARTS, load_solution_module, read_puzzle_text
from aoc_cli.scaffold import solution_file_path

NOT_DONE_PREFIX = "❌ "
NOT_DONE_LABEL = "not done"
ERROR_LABEL = "error"
MISSING_INPUT_LABEL = "no input.txt"

RESULTS_START_MARKER = "<!-- results:start -->"
RESULTS_END_MARKER = "<!-- results:end -->"


@dataclass(frozen=True)
class PartResult:
    """How long one part took, or the label saying why it has no answer."""

    elapsed_seconds: float | None
    unfinished_label: str = ""

    @property
    def is_done(self) -> bool:
        return self.elapsed_seconds is not None


@dataclass(frozen=True)
class DayResult:
    day: int
    part_results: tuple[PartResult, ...]


def build_unfinished_day_result(day: int, label: str) -> DayResult:
    """A day where no part has an answer, all for the same reason."""
    unfinished_part_result = PartResult(elapsed_seconds=None, unfinished_label=label)
    part_results = tuple(unfinished_part_result for _ in ALL_PARTS)
    return DayResult(day=day, part_results=part_results)


def run_part(solver: Callable[[str], object] | None, puzzle_text: str) -> PartResult:
    """Time one part. A missing solver or a None answer is not done; an exception is an error."""
    if solver is None:
        return PartResult(elapsed_seconds=None, unfinished_label=NOT_DONE_LABEL)
    start_seconds = time.perf_counter()
    try:
        answer = solver(puzzle_text)
    except Exception:
        return PartResult(elapsed_seconds=None, unfinished_label=ERROR_LABEL)
    end_seconds = time.perf_counter()
    if answer is None:
        return PartResult(elapsed_seconds=None, unfinished_label=NOT_DONE_LABEL)
    elapsed_seconds = end_seconds - start_seconds
    return PartResult(elapsed_seconds=elapsed_seconds)


def collect_day_result(project_root: Path, day: int) -> DayResult:
    """Run both parts of one day on input.txt without ever raising for a broken or missing day."""
    solution_path = solution_file_path(project_root, day)
    if not solution_path.is_file():
        return build_unfinished_day_result(day, NOT_DONE_LABEL)
    try:
        puzzle_text = read_puzzle_text(project_root, day, use_sample=False)
    except AocCliError:
        return build_unfinished_day_result(day, MISSING_INPUT_LABEL)
    try:
        solution_module = load_solution_module(solution_path)
    except Exception:
        return build_unfinished_day_result(day, ERROR_LABEL)

    part_results: list[PartResult] = []
    for part_number in ALL_PARTS:
        solver = getattr(solution_module, f"solve_{part_number}", None)
        part_result = run_part(solver, puzzle_text)
        part_results.append(part_result)
    return DayResult(day=day, part_results=tuple(part_results))


def collect_day_results(project_root: Path, days: Iterable[int]) -> list[DayResult]:
    return [collect_day_result(project_root, day) for day in days]


def format_duration(elapsed_seconds: float) -> str:
    """Same units as the Rust advent-of-code template: 166.0ns, 42.0µs, 3.2ms, 1.5s."""
    if elapsed_seconds < 1e-6:
        nanoseconds = elapsed_seconds * 1e9
        return f"{nanoseconds:.1f}ns"
    if elapsed_seconds < 1e-3:
        microseconds = elapsed_seconds * 1e6
        return f"{microseconds:.1f}µs"
    if elapsed_seconds < 1:
        milliseconds = elapsed_seconds * 1e3
        return f"{milliseconds:.1f}ms"
    return f"{elapsed_seconds:.1f}s"


def format_part_cell(part_result: PartResult) -> str:
    if part_result.elapsed_seconds is None:
        return NOT_DONE_PREFIX + part_result.unfinished_label
    duration_text = format_duration(part_result.elapsed_seconds)
    return f"`{duration_text}`"


def format_day_cell(project_root: Path, day: int) -> str:
    """Link the day to its solution file when there is one."""
    day_label = f"Day {day}"
    solution_path = solution_file_path(project_root, day)
    if not solution_path.is_file():
        return day_label
    relative_solution_path = solution_path.relative_to(project_root)
    return f"[{day_label}](./{relative_solution_path})"


def format_table_row(cells: Iterable[str]) -> str:
    joined_cells = " | ".join(cells)
    return f"| {joined_cells} |"


def render_results_markdown(project_root: Path, day_results: list[DayResult]) -> str:
    """A count of finished parts, one row of run times per day, then the total run time."""
    all_part_results = [part_result for day_result in day_results for part_result in day_result.part_results]
    done_part_results = [part_result for part_result in all_part_results if part_result.is_done]
    summary_line = f"Done: {len(done_part_results)} of {len(all_part_results)} parts."

    header_cells = ["Day", *(f"Part {part_number}" for part_number in ALL_PARTS)]
    separator_cells = [":---:" for _ in header_cells]
    table_lines = [format_table_row(header_cells), format_table_row(separator_cells)]
    for day_result in day_results:
        day_cell = format_day_cell(project_root, day_result.day)
        part_cells = [format_part_cell(part_result) for part_result in day_result.part_results]
        table_row = format_table_row([day_cell, *part_cells])
        table_lines.append(table_row)
    table_text = "\n".join(table_lines)

    done_elapsed_seconds = [part_result.elapsed_seconds for part_result in done_part_results]
    total_elapsed_seconds = sum(done_elapsed_seconds)
    total_duration_text = format_duration(total_elapsed_seconds)
    total_line = f"**Total: {total_duration_text}**"
    return f"{summary_line}\n\n{table_text}\n\n{total_line}"


def replace_results_section(readme_text: str, results_markdown: str) -> str:
    """Replace everything between the two results markers, keeping the markers."""
    start_marker_position = readme_text.find(RESULTS_START_MARKER)
    end_marker_position = readme_text.find(RESULTS_END_MARKER)
    if start_marker_position == -1 or end_marker_position < start_marker_position:
        raise AocCliError(
            f"README.md needs a {RESULTS_START_MARKER} line followed by a {RESULTS_END_MARKER} line "
            "to mark where the results table goes."
        )
    text_through_start_marker = readme_text[: start_marker_position + len(RESULTS_START_MARKER)]
    text_from_end_marker = readme_text[end_marker_position:]
    return f"{text_through_start_marker}\n{results_markdown}\n{text_from_end_marker}"


def update_readme_results(readme_path: Path, results_markdown: str) -> bool:
    """Write the results into README.md. Returns whether the file changed."""
    if not readme_path.is_file():
        raise AocCliError(f"{readme_path} not found.")
    current_readme_text = readme_path.read_text()
    updated_readme_text = replace_results_section(current_readme_text, results_markdown)
    if updated_readme_text == current_readme_text:
        return False
    readme_path.write_text(updated_readme_text)
    return True
