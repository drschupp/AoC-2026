from itertools import combinations_with_replacement, permutations, product
from typing import Iterable, Sequence, LiteralString
import re


def make_all_up_to_n_length_combinations(
    ops: Iterable[str | LiteralString], n
) -> list[list[str]]:
    ret = []
    for i in range(1, n + 1):
        c = product(ops, repeat=i)
        ret += list(c)
    return ret


def execute_commands(ops: Iterable[str], seed: int = 0) -> int:
    for op in ops:
        match list(op):
            case ["[", x, "]"]:
                # literal number
                seed = int(str(seed) + x)
            case ["[", "*", x, "]"]:
                # multiply by number
                seed = seed * int(x)
            case ["[", "/", x, "]"]:
                # divide by number
                seed = int(seed / int(x))
            case ["[", x, "-", ">", y, "]"]:
                # replace instance of x with y
                seed = int(str(seed).replace(x, y))
            case ["[", "o", "c", "t", "]"]:
                # digits of the octal representation
                seed = int(oct(seed)[2:])
            case ["[", "b", "k", "s", "p", "]"]:
                val = str(seed)[:-1]
                seed = int(val) if val != "" else 0
    return seed


def get_all_reachable(ops: Iterable[str | LiteralString]) -> list[int]:
    all_command_lists = make_all_up_to_n_length_combinations(ops, 3)
    reachable = [execute_commands(cmds) for cmds in all_command_lists]
    return sorted(list(set(reachable)))


def execute_commands_max_digits(
    ops: Iterable[str], seed: int = 0, max_digits: int = 4
) -> int:
    for op in ops:
        match list(op):
            case ["[", x, "]"]:
                # literal number
                cand = str(seed) + x
            case ["[", "*", x, "]"]:
                # multiply by number
                cand = seed * int(x)
            case ["[", "/", x, "]"]:
                # divide by number
                cand = int(seed / int(x))
            case ["[", x, "-", ">", y, "]"]:
                # replace instance of x with y
                cand = int(str(seed).replace(x, y))
            case ["[", "o", "c", "t", "]"]:
                # digits of the octal representation
                cand = int(oct(seed)[2:])
            case ["[", "b", "k", "s", "p", "]"]:
                val = str(seed)[:-1]
                cand = val if val != "" else "0"
            case _:
                raise Exception()
        seed = int(cand) if len(str(cand)) <= max_digits else seed
    return seed


def get_all_reachable_in_n_digits(ops, n) -> list[int]:
    reachable = [0]
    candidates = set(reachable)
    while candidates:
        candidate = candidates.pop()
        for op in ops:
            candidate_output = execute_commands_max_digits([op], candidate, 4)
            if candidate_output not in reachable:
                reachable += [candidate_output]
                candidates.add(candidate_output)
    return reachable


if __name__ == "__main__":
    puzzle = "[*5] [6] [0->9] [/3] [1->9] [bksp] [oct] [*6] [7]".split(" ")
    # reachable = get_all_reachable(puzzle)
    # print(reachable)
    # print(sum(reachable))

    reachable = get_all_reachable_in_n_digits(puzzle, 4)
    # print(reachable)
    print(sum(reachable))
