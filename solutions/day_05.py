"""Advent of Code 2026 - Day 5."""

import sys
from typing import List, Set


class NativeOperation:
    def __init__(self, operation: str) -> None:
        self.operation = operation

    def apply_operation(self, current_number: int) -> int:
        return 0


class AppendOperation(NativeOperation):
    def __init__(self, operation: str, number: int) -> None:
        super().__init__(operation)
        self.number = number

    def apply_operation(self, current_number: int) -> int:
        return current_number * 10 + self.number


class MultiplyOpeation(NativeOperation):
    def __init__(self, operation: str, number: int) -> None:
        super().__init__(operation)
        self.number = number

    def apply_operation(self, current_number: int) -> int:
        return current_number * self.number


class DivisionOperation(NativeOperation):
    def __init__(self, operation: str, number: int) -> None:
        super().__init__(operation)
        self.number = number

    def apply_operation(self, current_number: int) -> int:
        return current_number // self.number


class ReplaceOperation(NativeOperation):
    def __init__(self, operation: str, from_number: int, to_number: int) -> None:
        super().__init__(operation)
        self.from_number = from_number
        self.to_number = to_number

    def apply_operation(self, current_number: int) -> int:
        current_number_str = str(current_number)
        replaced_number_str = current_number_str.replace(
            str(self.from_number), str(self.to_number)
        )
        return int(replaced_number_str)


class OctOperation(NativeOperation):
    def __init__(self, operation: str) -> None:
        super().__init__(operation)

    def apply_operation(self, current_number: int) -> int:
        return int(oct(current_number)[2:])


class BackspaceOperation(NativeOperation):
    def __init__(self, operation: str) -> None:
        super().__init__(operation)

    def apply_operation(self, current_number: int) -> int:
        return current_number // 10


def _operation_factory(operation: str) -> NativeOperation:
    if "b" in operation:
        return BackspaceOperation(operation)
    elif "o" in operation:
        return OctOperation(operation)
    elif ">" in operation:
        return ReplaceOperation(operation, int(operation[0]), int(operation[-1]))
    elif "/" in operation:
        return DivisionOperation("/", int(operation[1:]))
    elif "*" in operation:
        return MultiplyOpeation("*", int(operation[1:]))
    else:
        return AppendOperation(operation, int(operation))


def solve_1(puzzle_input: str) -> int | str | None:
    lines = puzzle_input.splitlines()
    raw_operation = lines[0].split()

    operations = [_operation_factory(operation[1:-1]) for operation in raw_operation]

    results = []
    for operation_one in operations:
        for operation_two in operations:
            for operation_three in operations:
                results.append(
                    operation_one.apply_operation(
                        operation_two.apply_operation(
                            operation_three.apply_operation(0)
                        )
                    )
                )

    results_set = set(results)
    return sum(results_set)


def _solve_all_options_recursively(
    seen: Set[int], current_number: int, operations: List[NativeOperation]
) -> None:
    if current_number < 0 or current_number > 9999 or current_number in seen:
        return

    seen.add(current_number)

    for operation in operations:
        operation_result = operation.apply_operation(current_number)
        _solve_all_options_recursively(seen, operation_result, operations)


def solve_2(puzzle_input: str) -> int | str | None:
    lines = puzzle_input.splitlines()
    raw_operation = lines[0].split()
    sys.setrecursionlimit(10000)
    operations = [_operation_factory(operation[1:-1]) for operation in raw_operation]

    results = set()
    _solve_all_options_recursively(results, 0, operations)

    return sum(results)
