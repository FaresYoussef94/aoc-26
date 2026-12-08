"""Advent of Code 2026 - Day 3."""

from typing import List

TREE = "#"


def _get_map_from_input(puzzle_input: str) -> List[List[str]]:
    lines = puzzle_input.splitlines()
    map = []
    for line in lines:
        map.append(list(line))

    return map


def _is_square(i: int, j: int, k: int, map: List[List[str]]) -> bool:
    edge_length = k - j

    if i + edge_length >= len(map):
        return False

    return map[i + edge_length][j] == TREE and map[i + edge_length][k] == TREE


def _count_number_of_squares_in_line(i: int, j: int, map: List[List[str]]) -> int:
    number_of_squares = 0

    for k in range(j + 1, len(map[i])):
        if map[i][k] == TREE and _is_square(i, j, k, map):
            number_of_squares = number_of_squares + 1

    return number_of_squares


def solve_1(puzzle_input: str) -> int | str | None:
    map = _get_map_from_input(puzzle_input)

    number_of_squares = 0

    for i, _row in enumerate(map):
        for j, cell in enumerate(map[i]):
            if cell == TREE:
                number_of_squares = (
                    number_of_squares + _count_number_of_squares_in_line(i, j, map)
                )

    return number_of_squares


def _is_square_v2(i: int, j: int, k: int, l: int, map: List[List[str]]) -> bool:
    horizontal_diff = k - i
    vertical_diff = l - j

    if (
        i + vertical_diff >= len(map)
        or i + vertical_diff < 0
        or k + vertical_diff >= len(map)
        or k + vertical_diff < 0
    ):
        return False

    if (
        j - horizontal_diff < 0
        or j - horizontal_diff >= len(map[i])
        or l - horizontal_diff < 0
        or l - horizontal_diff >= len(map[i])
    ):
        return False

    return (
        map[i][j] == TREE
        and map[k][l] == TREE
        and map[i + vertical_diff][j - horizontal_diff] == TREE
        and map[k + vertical_diff][l - horizontal_diff] == TREE
    )


def _iterate_map_and_count_squares(i: int, j: int, map: List[List[str]]) -> int:
    starting_i = i
    starting_j = j + 1

    number_of_squares = 0

    for k in range(starting_i, len(map)):
        for l in range(starting_j, len(map[i])):
            if map[k][l] == TREE:
                if _is_square_v2(i, j, k, l, map):
                    number_of_squares = number_of_squares + 1
        starting_j = 0
    return number_of_squares


def solve_2(puzzle_input: str) -> int | str | None:
    map = _get_map_from_input(puzzle_input)
    number_of_squares = 0
    for i, _row in enumerate(map):
        for j, cell in enumerate(map[i]):
            if cell == TREE:
                number_of_squares = number_of_squares + _iterate_map_and_count_squares(
                    i, j, map
                )
    return number_of_squares / 2
