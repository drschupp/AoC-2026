import pytest
from pathlib import Path
from day9.pcbsolver import (
    process_input,
    pcb_printing_cost,
    deduce_traces,
    solve_board,
    build_traceboard,
    resolve_trace_board,
)


def test_pcb_printing_cost():
    testboard = process_input(Path("day9/data/test_print.txt"))
    cost = pcb_printing_cost(testboard)
    assert cost == 50104


@pytest.mark.parametrize(
    "pth, expected",
    [("day9/data/small_broken.txt", 290521), ("day9/data/med_broken.txt", 1853455)],
)
def test_deduce_traces_with_cost(pth, expected):
    testboard = process_input(Path(pth))

    filled_board = deduce_traces(build_traceboard(testboard))

    cost = pcb_printing_cost(resolve_trace_board(filled_board))

    assert cost == expected


@pytest.mark.parametrize(
    "pth, expected",
    [("day9/data/med_broken.txt", 2663193)],
)
def test_solve_with_cost(pth, expected):
    testboard = process_input(Path(pth))

    filled_board = solve_board(build_traceboard(testboard))

    assert filled_board is not None

    cost = pcb_printing_cost(resolve_trace_board(filled_board))

    assert cost == expected
