"""Command line entry point: `aoc pull <day>`, `aoc solve <day>` and `aoc readme`."""

import argparse
import os
import sys
from pathlib import Path

from aoc_cli import AocCliError
from aoc_cli.client import fetch_puzzle_input, fetch_puzzle_page, load_session_token
from aoc_cli.parsing import extract_question_markdown, extract_sample_input
from aoc_cli.results import collect_day_results, render_results_markdown, update_readme_results
from aoc_cli.runner import ALL_PARTS, run_day
from aoc_cli.scaffold import create_solution_file, puzzle_directory_path

DEFAULT_YEAR = 2026
YEAR_ENV_VAR = "AOC_YEAR"
FIRST_DAY = 1
LAST_DAY = 12


def find_project_root(start_directory: Path) -> Path:
    """Walk up from start_directory to the first directory containing pyproject.toml."""
    resolved_start = start_directory.resolve()
    candidate_directories = [resolved_start, *resolved_start.parents]
    for candidate_directory in candidate_directories:
        pyproject_path = candidate_directory / "pyproject.toml"
        if pyproject_path.is_file():
            return candidate_directory
    raise AocCliError(f"No pyproject.toml found in {resolved_start} or any parent directory.")


def parse_day_number(day_text: str) -> int:
    try:
        day_number = int(day_text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"day must be a number from {FIRST_DAY} to {LAST_DAY}, got {day_text!r}") from None
    if not FIRST_DAY <= day_number <= LAST_DAY:
        raise argparse.ArgumentTypeError(
            f"day must be from {FIRST_DAY} to {LAST_DAY} (Advent of Code has 12 days), got {day_number}"
        )
    return day_number


def read_default_year() -> int:
    year_text = os.environ.get(YEAR_ENV_VAR)
    if not year_text:
        return DEFAULT_YEAR
    try:
        return int(year_text)
    except ValueError:
        raise AocCliError(f"{YEAR_ENV_VAR} must be a year like 2026, got {year_text!r}") from None


def build_argument_parser(default_year: int) -> argparse.ArgumentParser:
    argument_parser = argparse.ArgumentParser(prog="aoc", description="Advent of Code helper: pull puzzles and run solutions.")
    subcommand_parsers = argument_parser.add_subparsers(dest="command", required=True)

    year_help = f"puzzle year (default: ${YEAR_ENV_VAR} or {DEFAULT_YEAR}; currently {default_year})"
    day_help = f"puzzle day, {FIRST_DAY}-{LAST_DAY}"

    pull_parser = subcommand_parsers.add_parser("pull", help="download question, sample and input; scaffold the solution file")
    pull_parser.add_argument("day", type=parse_day_number, help=day_help)
    pull_parser.add_argument("--year", type=int, default=default_year, help=year_help)
    pull_parser.add_argument("--force", action="store_true", help="re-download input.txt even if it exists (never overwrites solutions)")

    solve_parser = subcommand_parsers.add_parser("solve", help="run solutions/day_XX.py against the puzzle input")
    solve_parser.add_argument("day", type=parse_day_number, help=day_help)
    solve_parser.add_argument("--year", type=int, default=default_year, help=year_help)
    solve_parser.add_argument("--sample", action="store_true", help="use sample.txt instead of input.txt")
    solve_parser.add_argument("--part", type=int, choices=ALL_PARTS, help="run only this part")

    subcommand_parsers.add_parser("readme", help="time every day on input.txt and rewrite the timing table in README.md")
    return argument_parser


def report_file_action(action: str, file_path: Path, project_root: Path, note: str = "") -> None:
    """Print e.g. `wrote   puzzles/day_01/question.md` with an optional note in parentheses."""
    relative_path = file_path.relative_to(project_root)
    note_suffix = f" ({note})" if note else ""
    print(f"{action:<8}{relative_path}{note_suffix}")


def pull_command(project_root: Path, year: int, day: int, force: bool) -> None:
    session_token = load_session_token()
    puzzle_directory = puzzle_directory_path(project_root, day)
    puzzle_directory.mkdir(parents=True, exist_ok=True)

    page_html = fetch_puzzle_page(year, day, session_token)
    question_markdown = extract_question_markdown(page_html)
    question_path = puzzle_directory / "question.md"
    question_path.write_text(question_markdown)
    report_file_action("wrote", question_path, project_root)

    sample_text = extract_sample_input(page_html)
    sample_path = puzzle_directory / "sample.txt"
    if sample_text is None:
        report_file_action("skipped", sample_path, project_root, "no sample block found on the page")
    else:
        sample_path.write_text(sample_text)
        report_file_action("wrote", sample_path, project_root)

    input_path = puzzle_directory / "input.txt"
    if input_path.exists() and not force:
        report_file_action("skipped", input_path, project_root, "already cached; use --force to re-download")
    else:
        input_text = fetch_puzzle_input(year, day, session_token)
        input_path.write_text(input_text)
        report_file_action("wrote", input_path, project_root)

    solution_path, was_created = create_solution_file(project_root, year, day)
    if was_created:
        report_file_action("created", solution_path, project_root)
    else:
        report_file_action("skipped", solution_path, project_root, "already exists, never overwritten")


def solve_command(project_root: Path, day: int, use_sample: bool, part: int | None) -> None:
    parts = ALL_PARTS if part is None else (part,)
    result_lines = run_day(project_root, day, use_sample=use_sample, parts=parts)
    for result_line in result_lines:
        print(result_line, flush=True)


def readme_command(project_root: Path) -> None:
    all_days = range(FIRST_DAY, LAST_DAY + 1)
    day_results = collect_day_results(project_root, all_days)
    results_markdown = render_results_markdown(project_root, day_results)
    readme_path = project_root / "README.md"
    was_changed = update_readme_results(readme_path, results_markdown)
    note = "" if was_changed else "results unchanged"
    action = "wrote" if was_changed else "skipped"
    report_file_action(action, readme_path, project_root, note)


def main(argv: list[str] | None = None) -> int:
    try:
        default_year = read_default_year()
        argument_parser = build_argument_parser(default_year)
        arguments = argument_parser.parse_args(argv)
        current_directory = Path.cwd()
        project_root = find_project_root(current_directory)
        if arguments.command == "pull":
            pull_command(project_root, arguments.year, arguments.day, arguments.force)
        elif arguments.command == "solve":
            solve_command(project_root, arguments.day, arguments.sample, arguments.part)
        else:
            readme_command(project_root)
    except AocCliError as cli_error:
        print(f"error: {cli_error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
