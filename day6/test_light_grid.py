import pytest
from pathlib import Path
from day6.light_grid import Grid, Light, process_input


def test_get_center_node():
    test = process_input(Path("day6/data/test.txt"))
    grid = Grid()
    for light_id, light_connections in test:
        grid.add(light_id, light_connections)

    assert grid.get_center_node() == "6"
