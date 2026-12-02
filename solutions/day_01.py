"""Advent of Code 2026 - Day 1."""

from typing import List


def _get_ids(puzzle_input: str) -> List[int]:
    lines = puzzle_input.splitlines()
    count = []
    count[:1000] = [0] * 1000

    for line in lines:
        id = int(line)
        count[id] = count[id] + 1 if count[id] is not None else 1

    return count


def _top_three_ids(ids: List[int]) -> (int, int, int):
    i_id = 0
    j_id = 0
    k_id = 0
    i_count = 0
    j_count = 0
    k_count = 0

    for id, count in enumerate(ids):

        if count > i_count:
            k_id = j_id
            k_count = j_count
            j_id = i_id
            j_count = i_count
            i_id = id
            i_count = count
        elif count > j_count:
            k_id = j_id
            k_count = j_count
            j_id = id
            j_count = count
        elif count > k_count:
            k_count = count
            k_id = id

    return (i_id, j_id, k_id)


def _lowest_three_ids(ids: List[int]) -> (int, int, int):
    i_id = -1
    j_id = -1
    k_id = -1
    i_count = 1000000
    j_count = 1000000
    k_count = 1000000

    for id, count in enumerate(ids):

        if count < i_count and count > 0:
            k_id = j_id
            k_count = j_count
            j_id = i_id
            j_count = i_count
            i_id = id
            i_count = count
        elif count < j_count and count > 0:
            k_id = j_id
            k_count = j_count
            j_id = id
            j_count = count
        elif count < k_count and count > 0:
            k_count = count
            k_id = id

    return (i_id, j_id, k_id)


def solve_1(puzzle_input: str) -> int | str | None:
    ids = _get_ids(puzzle_input)
    i, j, k = _top_three_ids(ids)
    return i * j * k


def solve_2(puzzle_input: str) -> int | str | None:
    ids = _get_ids(puzzle_input)
    i, j, k = _lowest_three_ids(ids)
    return i * j * k
