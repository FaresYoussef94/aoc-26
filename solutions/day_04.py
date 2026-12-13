"""Advent of Code 2026 - Day 4."""


def _get_number_of_correct_instruction(barcode: str) -> int:
    return max(
        len(set([instruction for instruction in barcode if instruction != "?"])), 1
    )


def _get_minimum_program_length(barcode: str) -> int:
    min_program_length = _get_number_of_correct_instruction(barcode)
    max_program_length = len(barcode)
    result = len(barcode)

    for possbile_increments in range(min_program_length, max_program_length):
        is_successsful = True

        for i, instruction in enumerate(barcode):
            if instruction == "?":
                continue

            for j in range(i, max_program_length, possbile_increments):
                if barcode[j] != instruction and barcode[j] != "?":
                    is_successsful = False
                    break

        if is_successsful:
            result = possbile_increments
            break

    return result


def solve_1(puzzle_input: str) -> int | str | None:
    lines = puzzle_input.splitlines()
    result = 0
    for barcode in lines:
        result = result + _get_minimum_program_length(barcode)

    return result


def solve_2(puzzle_input: str) -> int | str | None:
    lines = puzzle_input.splitlines()
    barcode = "".join(lines)
    return _get_minimum_program_length(barcode)
