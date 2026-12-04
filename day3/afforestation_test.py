import pytest
from day3.afforestation import (
    find_all_squares,
    get_test_samples,
    find_all_squares_with_rotation,
)
from pathlib import Path


@pytest.mark.parametrize(
    "expected, id, input", list(get_test_samples(Path("day3/data/test")))
)
def test_find_all_squares(expected, id, input):
    n_squares = find_all_squares(input)
    assert (
        n_squares == expected
    ), f"Got {n_squares}, expected {expected}, on {expected}.{id}"


@pytest.mark.parametrize(
    "expected, id, input", list(get_test_samples(Path("day3/data/test_rotations")))
)
def test_find_all_squares_with_rotation(expected, id, input):
    n_squares = find_all_squares_with_rotation(input)
    assert (
        n_squares == expected
    ), f"Got {n_squares}, expected {expected}, on {expected}.{id}"
