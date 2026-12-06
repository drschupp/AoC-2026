import pytest
from day5.microwave import execute_commands, get_all_reachable


@pytest.mark.parametrize(
    "expected, ops",
    [
        (1, "[9] [oct] [bksp]"),
        (2, "[9] [/2] [/2]"),
        (4, "[9] [/2]"),
        (5, "[9] [oct] [/2]"),
        (8, "[9] [*9] [bksp]"),
        (9, "[9] "),
        (11, "[9] [oct]"),
        (13, "[9] [oct] [oct]"),
        (36, "[9] [/2] [*9]"),
        (40, "[9] [*9] [/2]"),
        (49, "[9] [9] [/2]"),
        (81, "[9] [*9]"),
        (89, "[9] [*9] [1->9]"),
        (99, "[9] [9]"),
        (119, "[9] [oct] [9]"),
        (121, "[9] [*9] [oct]"),
        (143, "[9] [9] [oct]"),
        (729, "[9] [*9] [*9]"),
        (819, "[9] [*9] [9]"),
        (891, "[9] [9] [*9]"),
        (999, "[9] [9] [9]"),
    ],
)
def test_execute_commands(expected, ops):
    cmds = ops.split(" ")
    val = execute_commands(cmds)
    assert val == expected, f"Got {val} instead of {expected} for {ops}"


def test_get_all_reachable():
    test = "[9] [*9] [/2] [1->9] [oct] [bksp]".split(" ")
    reachable = get_all_reachable(test)
    assert sum(reachable) == 4268
