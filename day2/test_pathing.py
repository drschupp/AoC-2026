import pytest
from day2.pathing import get_robot_travel_distance, get_longest_travel_distance


@pytest.mark.parametrize(
    "program, expected", [("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)]
)
def test_get_robot_travel_distance(program, expected):
    dist = get_robot_travel_distance(program, "roygbv")
    assert dist == expected


@pytest.mark.parametrize(
    "program, expected",
    [("rybryb", 32), ("vrvbvg", 33), ("groovyyoyo", 55), ("roygbvroygbvroygbv", 103)],
)
def test_get_longest_travel_distance(program, expected):
    dist = get_longest_travel_distance(program, "roygbv")
    assert dist == expected
