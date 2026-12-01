from day1.supplies import (
    process_input,
    get_most_common_id_composite,
    get_least_common_id_composite,
)
from pathlib import Path
import pytest


@pytest.mark.parametrize("path_in, expected", [("day1/data/test.txt", 186276)])
def test_get_most_common_composite(path_in, expected):
    test_input = process_input(Path(path_in))

    composite = get_most_common_id_composite(test_input)

    assert composite == expected


@pytest.mark.parametrize("path_in, expected", [("day1/data/test.txt", 193050)])
def test_get_least_common_composite(path_in, expected):
    test_input = process_input(Path(path_in))

    composite = get_least_common_id_composite(test_input)

    assert composite == expected
