"""Advent of Code 2026 - Day 2."""

FIXED_PATH = "roygbv"


def get_next_step_position(step: str) -> int:
    return FIXED_PATH.find(step)


def solve_1(puzzle_input: str) -> int | str | None:
    lines = puzzle_input.splitlines()
    program_steps = list(lines)
    current_position = 0
    movement_sum = 0

    for step in program_steps[0]:
        next_position = get_next_step_position(step)
        if next_position > current_position:
            movement_sum = movement_sum + next_position - current_position
        elif next_position < current_position:
            movement_sum = (
                movement_sum + FIXED_PATH.__len__() - current_position + next_position
            )
        else:
            movement_sum = movement_sum + FIXED_PATH.__len__()

        current_position = next_position

    return movement_sum


def solve_2(puzzle_input: str) -> int | str | None:
    lines = puzzle_input.splitlines()
    program = lines[0]

    r_count = program.count("r")
    v_count = program.count("v")
    b_count = program.count("b")
    g_count = program.count("g")
    y_count = program.count("y")
    o_count = program.count("o")

    rearragned_program = (
        "r" * r_count
        + "v" * v_count
        + "b" * b_count
        + "g" * g_count
        + "y" * y_count
        + "o" * o_count
    )

    return solve_1(rearragned_program)
