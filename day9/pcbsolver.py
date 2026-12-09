from pathlib import Path
from pprint import pprint
from math import sumprod
from copy import deepcopy
import sys

# connections
# N, S, E, W
trace_options = {
    "F": (0, 1, 0, 1),
    "7": (0, 1, 1, 0),
    "J": (1, 0, 1, 0),
    "L": (1, 0, 0, 1),
    "-": (0, 0, 1, 1),
    "|": (1, 1, 0, 0),
}

trace_map = {v: k for k, v in trace_options.items()}

conns = ("N", "S", "E", "W")
conn_map = {k: i for i, k in enumerate(conns)}


class InvalidConnection(Exception):
    pass


class TooManyConnections(Exception):
    pass


class Trace:
    def __init__(self):
        self.connections = [0, 0, 0, 0]
        self.banned = [0, 0, 0, 0]
        self.trace = "."
        self.placed = False

    def add_connection(self, connection: str):
        # print(self.connections)
        if self.connections[conn_map[connection]] == 1:
            # already connected
            return
        if connection not in conn_map:
            raise InvalidConnection()
        if sum(self.connections) >= 2:
            raise TooManyConnections()
        if not self.banned[conn_map[connection]]:
            self.connections[conn_map[connection]] = 1
        if sum(self.connections) == 2:
            self.trace = trace_map[tuple(self.connections)]  # type: ignore

    def add_banned(self, connection: str):
        self.banned[conn_map[connection]] = 1

    def is_constrained_to(self) -> str | None:
        if self.trace != ".":
            return None if self.placed else self.trace
        if sum(self.banned) == 2:
            candidate_dirs = [1 - x for x in self.banned]
            return trace_map[tuple(candidate_dirs)]  # type: ignore
        return None

    def candidate_traces(self) -> list[str]:
        return [
            v
            for k, v in trace_map.items()
            if (sumprod(self.banned, k) == 0)
            and (sumprod(self.connections, k) == sum(self.connections))
        ]


Tpos = tuple[int, int]
TTraceboard = list[list[Trace]]
TStringboard = list[list[str]]


def pcb_printing_cost(board: TStringboard) -> int:
    costs = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13, "#": 0, ".": 0}
    x_scale = 1000
    y_scale = 1
    total_cost = 0
    for y, row in enumerate(board):
        for x, val in enumerate(row):
            scale_x = x * x_scale
            scale_y = y * y_scale
            cost = costs[val] * (1 + scale_x + scale_y)
            total_cost += cost
    return total_cost


def process_input(pth: Path) -> TStringboard:
    with open(pth) as fin:
        return [list(x) for x in fin.read().splitlines()]


def resolve_trace_board(board: TTraceboard) -> TStringboard:
    return [[trace.trace for trace in row] for row in board]


def add_trace_to_board_at_pos(trace_board: TTraceboard, pos: Tpos, val: str):
    xlim = len(trace_board[0]) - 1
    ylim = len(trace_board) - 1
    x, y = pos
    if val != ".":
        trace_board[y][x].placed = True
    match val:
        case "F":
            trace_board[y][x].add_connection("S")
            trace_board[y][x].add_connection("W")
            trace_board[y + 1][x].add_connection("N")
            trace_board[y][x + 1].add_connection("E")
            if y != 0:
                trace_board[y - 1][x].add_banned("S")
            if x != 0:
                trace_board[y][x - 1].add_banned("W")
        case "7":
            trace_board[y][x].add_connection("S")
            trace_board[y][x].add_connection("E")
            trace_board[y + 1][x].add_connection("N")
            trace_board[y][x - 1].add_connection("W")
            if y != 0:
                trace_board[y - 1][x].add_banned("S")
            if x != xlim:
                trace_board[y][x + 1].add_banned("E")
        case "J":
            trace_board[y][x].add_connection("N")
            trace_board[y][x].add_connection("E")
            trace_board[y - 1][x].add_connection("S")
            trace_board[y][x - 1].add_connection("W")
            if y != ylim:
                trace_board[y + 1][x].add_banned("N")
            if x != xlim:
                trace_board[y][x + 1].add_banned("E")
        case "L":
            trace_board[y][x].add_connection("N")
            trace_board[y][x].add_connection("W")
            trace_board[y - 1][x].add_connection("S")
            trace_board[y][x + 1].add_connection("E")
            if y != ylim:
                trace_board[y + 1][x].add_banned("N")
            if x != 0:
                trace_board[y][x - 1].add_banned("W")
        case "-":
            trace_board[y][x].add_connection("E")
            trace_board[y][x].add_connection("W")
            trace_board[y][x - 1].add_connection("W")
            trace_board[y][x + 1].add_connection("E")
            if y != ylim:
                trace_board[y + 1][x].add_banned("N")
            if y != 0:
                trace_board[y - 1][x].add_banned("S")
        case "|":
            trace_board[y][x].add_connection("N")
            trace_board[y][x].add_connection("S")
            trace_board[y - 1][x].add_connection("S")
            # print(x, y)
            trace_board[y + 1][x].add_connection("N")
            if x != xlim:
                trace_board[y][x + 1].add_banned("E")
            if x != 0:
                trace_board[y][x - 1].add_banned("W")
        case "#":
            trace_board[y][x].trace = "#"
            if x != xlim:
                trace_board[y][x + 1].add_banned("E")
            if x != 0:
                trace_board[y][x - 1].add_banned("W")
            if y != ylim:
                # print("not at limit", y, ylim)
                trace_board[y + 1][x].add_banned("N")
            if y != 0:
                trace_board[y - 1][x].add_banned("S")
        case ".":
            pass
        case _:
            raise Exception("Invalid input")


def build_traceboard(board: TStringboard) -> TTraceboard:
    xlim = len(board[0]) - 1
    ylim = len(board) - 1
    trace_board = [[Trace() for _ in range(xlim + 1)] for _ in range(ylim + 1)]
    for y, row in enumerate(board):
        for x, val in enumerate(row):
            if x == 0:
                trace_board[y][x].add_banned("E")
            if y == 0:
                trace_board[y][x].add_banned("N")
            if x == xlim:
                trace_board[y][x].add_banned("W")
            if y == ylim:
                trace_board[y][x].add_banned("S")
            add_trace_to_board_at_pos(trace_board, (x, y), val)
    return trace_board


def deduce_traces(trace_board: TTraceboard) -> TTraceboard:
    updates = 1
    while updates > 0:
        updates = 0
        for y, row in enumerate(trace_board):
            for x, trace in enumerate(row):
                if (val := trace.is_constrained_to()) is not None:
                    add_trace_to_board_at_pos(trace_board, (x, y), val)
                    updates += 1
    return trace_board


def is_solved(trace_board: TTraceboard) -> bool:
    for y, row in enumerate(trace_board):
        for x, trace in enumerate(row):
            if trace.trace == ".":
                return False
    return True


def is_busted(trace_board: TTraceboard) -> bool:
    # adapted from https://www.geeksforgeeks.org/python/kruskals-algorithm-in-python/
    n_solvable = sum(trace.trace != "#" for row in trace_board for trace in row)
    parent: dict[Tpos, Tpos] = {}
    size: dict[Tpos, int] = {}

    def find(p: Tpos) -> Tpos:
        if p not in parent:
            parent[p] = p
        if p not in size:
            size[p] = 1
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    for y, row in enumerate(trace_board):
        for x, trace in enumerate(row):
            for edge, neighbor in (("W", (x + 1, y)), ("S", (x, y + 1))):
                if trace.connections[conn_map[edge]]:
                    a, b = find((x, y)), find(neighbor)
                    if a == b:  # loop is closed
                        return size[a] < n_solvable
                    parent[a] = b
                    size[b] += size[a]
    return False


def solve_board(board: TTraceboard) -> TTraceboard | None:
    try:
        board = deduce_traces(board)
    except:
        return None
    if is_busted(board):
        return None
    if is_solved(board):
        return board
    for y, row in enumerate(board):
        for x, trace in enumerate(row):
            if trace.trace == ".":
                candidates = trace.candidate_traces()
                for candidate in candidates:
                    new_board = deepcopy(board)
                    try:
                        add_trace_to_board_at_pos(new_board, (x, y), candidate)
                    except:
                        continue
                    new_board = solve_board(new_board)
                    if new_board is not None:
                        return new_board
                return None  # every candidate failed
    return None


if __name__ == "__main__":
    testboard = process_input(Path("day9/data/puzzle.txt"))
    filled_board = solve_board(build_traceboard(testboard))
    if filled_board is None:
        print("No Solution")
        sys.exit()
    # print(filled_board[0][4].candidate_traces())
    stringboard = resolve_trace_board(filled_board)
    pprint(stringboard)
    print(pcb_printing_cost(stringboard))
