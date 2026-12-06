import pytest
from pathlib import Path
from day4.barcodes import (
    get_number_of_instructions,
    get_total_number_of_instructions,
    process_long_input,
)


@pytest.mark.parametrize(
    "barcode,expected",
    [
        ("rgbrgbrgbr", 3),
        ("?rv", 2),
        ("o??v???y", 5),
        ("??bg?v??", 4),
        ("??b?????", 1),
        ("???", 1),
    ],
)
def test_get_number_of_instructions(barcode, expected):
    n_inst = get_number_of_instructions(barcode)
    assert n_inst == expected, f"{barcode} got {n_inst}, expected {expected}"


def test_get_total_number_of_instructions():
    n_inst = get_total_number_of_instructions(Path("day4/data/test.txt"))
    assert n_inst == 16


def test_get_number_of_instructions_long():
    barcode = process_long_input(Path("day4/data/test_long.txt"))
    n_inst = get_number_of_instructions(barcode)
    assert n_inst == 16
