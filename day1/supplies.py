from pathlib import Path
from functools import reduce
from typing import Literal


def get_most_common_id_composite(ids: list[int]) -> int:
    mci = get_n_common_ids(ids, 3, "most")
    return reduce(lambda x, y: x * y, mci)


def get_least_common_id_composite(ids: list[int]) -> int:
    lci = get_n_common_ids(ids, 3, "least")
    return reduce(lambda x, y: x * y, lci)


def get_n_common_ids(
    ids: list[int], n: int, mode: Literal["most", "least"]
) -> list[int]:
    distinct_ids = list(set(ids))
    index = dict.fromkeys(distinct_ids, 0)
    for id in ids:
        index[id] += 1
    sorted_index = dict(
        sorted(index.items(), key=lambda item: item[1], reverse=(mode == "most"))
    )
    return list(sorted_index.keys())[:n]


def process_input(p: Path) -> list[int]:
    with open(p) as fin:
        strlist = fin.read().splitlines()
        return [int(x) for x in strlist]


if __name__ == "__main__":
    puzzle_input = process_input(Path("day1/data/puzzle.txt"))
    print(get_most_common_id_composite(puzzle_input))
    print(get_least_common_id_composite(puzzle_input))
