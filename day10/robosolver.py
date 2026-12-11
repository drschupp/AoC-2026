from collections import deque
from functools import reduce
from math import inf, sqrt
from pathlib import Path
from pprint import pprint
import operator
from typing import Iterable
from heapq import heappush, heappop

Tboard = list[list[str]]
Tpos = tuple[int, int]


def add_pos(p1: Tpos, p2: Tpos) -> Tpos:
    return tuple(map(operator.add, p1, p2))  # type: ignore


def pos_dist(p1: Tpos, p2: Tpos) -> float:
    return sqrt(sum([(x1 - x2) ** 2 for x1, x2 in zip(p1, p2)]))


def process_input(pth: Path) -> list[Tboard]:
    with open(pth) as fin:
        lines = fin.read().splitlines()
        board_size = len(lines[0])
        cuts: list[int] = []
        for idx, line in enumerate(lines):
            if len(line) != board_size:
                cuts += [idx, idx + 1]
                board_size = len(lines[idx + 1])
        print(cuts)
        cuts = [0] + cuts + [len(lines)]
        print(cuts)
        line_groups = [
            [list(l) for l in lines[cuts[i] : cuts[i + 1]]]
            for i in range(len(cuts) - 1)
        ]
        ret = [lg for lg in line_groups if lg != [[]]]
        # pprint(ret, width=200)
        return ret


def get_robot_positions(board: Tboard) -> list[Tpos]:
    out: list[Tpos] = []
    for y, row in enumerate(board):
        for x, val in enumerate(row):
            if val == "@":
                out.append((x, y))
    return out


movements: list[Tpos] = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def b_at(board: Tboard, pos: Tpos) -> str:
    return board[pos[1]][pos[0]]


def bfs(board: Tboard, start: Tpos, target="S") -> list[Tpos]:
    walls: list[str] = ["#"]
    visited: dict[Tpos, Tpos | None] = {}
    queue: deque[Tpos] = deque()
    visited[start] = None
    queue.append(start)
    while queue:
        m = queue.popleft()
        if b_at(board, m) == target:
            path = []
            while m:
                path.append(m)
                m = visited[m]
            return path[::-1]
        for movement in movements:
            neighbor = add_pos(m, movement)
            if b_at(board, neighbor) not in walls and neighbor not in visited:
                visited[neighbor] = m
                queue.append(neighbor)
    raise Exception("no path possible")


def process_board(board: Tboard) -> list[int]:
    robots = get_robot_positions(board)
    ret: list[int] = []
    for robot in robots:
        # pprint(board, width=140)
        # print(robot)
        moves = bfs(board, robot)
        # print(robot, len(moves))
        # bfs includes the source node in moves
        ret.append(len(moves) - 1)
    return ret


def get_moves_prod(boards: list[Tboard]) -> int:
    moves = [sum(process_board(board)) for board in boards]
    return reduce(lambda x, y: x * y, moves)


def heuristic(bots: Iterable[Tpos], targets: Iterable[Tpos]):
    return max([pos_dist(bot, target) for bot, target in zip(bots, targets)])


def simultaneous_bfs(board, start: list[Tpos], target="S"):
    # too slow
    walls: list[str] = ["#"]
    visited: dict[tuple[Tpos, ...], tuple[Tpos, ...] | None] = {}
    queue: deque[tuple[Tpos, ...]] = deque()
    start_tup = tuple(p for p in start)
    visited[start_tup] = None
    queue.append(start_tup)
    while queue:
        ms = queue.popleft()
        # print(ms)
        if all([(b_at(board, m) == target) for m in ms]):
            path = []
            while ms:
                path.append(ms)
                ms = visited[ms]
            return path[::-1]
        for movement in movements:
            candidates = [add_pos(m, movement) for m in ms]
            neighbor = tuple(
                candidates[i] if b_at(board, candidates[i]) not in walls else ms[i]
                for i in range(len(candidates))
            )
            # print("candidates,ms,neighbor", candidates, ms, neighbor)
            if neighbor not in visited:
                visited[neighbor] = ms
                queue.append(neighbor)
    raise Exception("no path possible")


def get_shelter_positions(board) -> list[Tpos]:
    out: list[Tpos] = []
    for y, row in enumerate(board):
        for x, val in enumerate(row):
            if val == "S":
                out.append((x, y))
    return out


def steps_to_nearest_shelter(board: Tboard) -> dict[Tpos, int]:
    steps: dict[Tpos, int] = {}
    queue: deque[Tpos] = deque()
    shelters = get_shelter_positions(board)
    for shelter in shelters:
        steps[shelter] = 0
        queue.append(shelter)

    while queue:
        pos = queue.popleft()
        for movement in movements:
            neighbor = add_pos(pos, movement)
            if b_at(board, neighbor) != "#" and neighbor not in steps:
                steps[neighbor] = steps[pos] + 1
                queue.append(neighbor)
    return steps


Tstate = tuple[Tpos, ...]


def simultaneous_astar(board: Tboard, robots: list[Tpos]):
    steps_to_shelter = steps_to_nearest_shelter(board)

    def heuristic(bots: Tstate) -> float:
        return max(steps_to_shelter[bot] for bot in bots)

    start = tuple(robots)
    fewest_moves: dict[Tstate, int] = {start: 0}
    frontier = [(heuristic(start), 0, start)]

    while frontier:
        heur_est, moves, state = heappop(frontier)
        if moves > fewest_moves[state]:
            continue  # got here more cheaply
        if all(b_at(board, pos) == "S" for pos in state):
            return moves
        for movement in movements:
            candidates = [add_pos(bot, movement) for bot in state]
            neighbor = neighbor = tuple(
                candidates[i] if b_at(board, candidates[i]) != "#" else state[i]
                for i in range(len(candidates))
            )
            if moves + 1 < fewest_moves.get(neighbor, inf):
                fewest_moves[neighbor] = moves + 1
                estimate = moves + 1 + heuristic(neighbor)
                if estimate < inf:
                    heappush(frontier, (estimate, moves + 1, neighbor))
    raise Exception("no path possible")


def process_bots_simultaneously(board: Tboard) -> int:
    robots = get_robot_positions(board)
    targets = [bfs(board, bot)[-1] for bot in robots]
    # moves = simultaneous_bfs(board, robots)
    moves = simultaneous_astar(board, robots)
    # print(moves)
    print("Processed board")
    return moves


def get_simultaneous_moves_prod(boards: list[Tboard]) -> int:
    moves = [process_bots_simultaneously(board) for board in boards]
    return reduce(lambda x, y: x * y, moves)


if __name__ == "__main__":
    test = process_input(Path("day10/data/puzzle.txt"))
    print(get_simultaneous_moves_prod(test))
