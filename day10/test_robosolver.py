import pytest
from pathlib import Path
from day10.robosolver import get_moves_prod, process_input, get_simultaneous_moves_prod


@pytest.mark.parametrize(
    "pth, expected",
    [
        ("day10/data/small_example.txt", 28),
        ("day10/data/med_example.txt", 48384),
    ],
)
def test_get_moves_prod(pth, expected):
    boards = process_input(Path(pth))

    moves = get_moves_prod(boards)

    assert moves == expected


@pytest.mark.parametrize(
    "pth, expected",
    [
        ("day10/data/small_example.txt", 21),
        ("day10/data/med_example.txt", 11424),
    ],
)
def test_get_simultaneous_moves_prod(pth, expected):
    boards = process_input(Path(pth))

    moves = get_simultaneous_moves_prod(boards)

    assert moves == expected
