# advent_of_code_26

Small personal CLI for Advent of Code 2026: download a day's puzzle, scaffold a solution, run it.

## Setup

```sh
uv sync
```

Session token: log in at https://adventofcode.com, open browser devtools, and copy the value of the
cookie named `session`. Provide it either as an environment variable or a file:

```sh
export AOC_SESSION=...            # or:
mkdir -p ~/.config/aoc && printf '%s' '...' > ~/.config/aoc/token && chmod 600 ~/.config/aoc/token
```

TLS: if your Python has no default CA bundle (e.g. mise-installed CPython), the client uses the first
existing system bundle (`/etc/pki/tls/certs/ca-bundle.crt`, ...) unless `SSL_CERT_FILE`/`SSL_CERT_DIR` is set.

## Commands

```sh
uv run aoc pull 3            # question.md + sample.txt (always refreshed), input.txt (cached), solutions/day_03.py (if missing)
uv run aoc pull 3 --force    # also re-download input.txt (solution files are never overwritten)
uv run aoc solve 3           # run solve_1 / solve_2 on input.txt
uv run aoc solve 3 --sample  # run on sample.txt
uv run aoc solve 3 --part 2  # run one part only
```

Days are 1-12. The year defaults to 2026; override with `--year` or `AOC_YEAR`. `aoc` works from any
subdirectory of the project. There is no answer submission.

## Solving a day

Run these from the project root or any subdirectory. To drop the `uv run` prefix, run
`source .venv/bin/activate` once per shell.

1. Pull the puzzle when it unlocks (midnight US Eastern):
   ```sh
   uv run aoc pull 3
   ```
   Read `puzzles/day_03/question.md`. Check that `puzzles/day_03/sample.txt` matches the example in
   the question. It is the first code block on the page, which is usually but not always the example.
2. Write `solve_1` in `solutions/day_03.py`. It receives the whole input as one string, with the
   trailing newline removed, and returns the answer (`int` or `str`). Returning `None` shows as "not implemented".
3. Check it against the sample, then run it on your real input:
   ```sh
   uv run aoc solve 3 --sample
   uv run aoc solve 3
   ```
   Output looks like `Part 1: 12345  (3.2 ms)`. Submit the answer on the website.
4. For part 2, pull again to get the part 2 text. This refreshes `question.md`, and your solution and
   input are kept:
   ```sh
   uv run aoc pull 3
   ```
   The solution file already has an empty `solve_2` to fill in. `aoc solve 3` runs both parts. Use
   `--part 2` to run only part 2.

Your solution file is re-read on every run. Errors print a full traceback that points at your line.

## Layout

```
src/aoc_cli/        CLI code (cli, client, parsing, scaffold, runner)
solutions/day_XX.py your solutions: solve_1(puzzle_input) and solve_2(puzzle_input), both scaffolded
                    (solve_2 is optional: if removed, solve reports it as not defined)
puzzles/day_XX/     question.md, sample.txt, input.txt (question.md and input.txt are git-ignored)
tests/              pytest suite, no network: uv run pytest -q
```
