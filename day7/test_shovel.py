import pytest
from pathlib import Path
from day7.shovel import parse_input, process_input, Proposition


def test_resolve_prop():
    test = parse_input(process_input(Path("day7/data/test.txt")))
    shovel_position = test["SHOVEL"].resolve_position(test)

    assert shovel_position == (10185, 13797)
