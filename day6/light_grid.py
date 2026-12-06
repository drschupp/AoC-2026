from pathlib import Path
from collections import deque
import math
from functools import cache


class Light:
    def __init__(self, id: str, connections=[]):
        self.id: str = id
        self.connections: set[str] = set(connections)

    def connect(self, other: Light):
        self.connections.add(other.id)
        other.connections.add(self.id)

    def __sub__(self, other: Light):
        self.connect(other)

    def __repr__(self):
        return str((self.id, self.connections))


class Grid:
    def __init__(self, nodes={}):
        self.nodes: dict[str, Light] = nodes

    def get_or_create(self, node_id: str) -> Light:
        if node_id not in self.nodes:
            node = Light(node_id)
            self.nodes[node_id] = node
        else:
            node = self.nodes[node_id]
        return node

    def add(self, node_id: str, connections: list[str]):
        node = self.get_or_create(node_id)
        for conn in connections:
            conn_node = self.get_or_create(conn)
            node.connect(conn_node)

    def __repr__(self):
        return str(self.nodes)

    def corners(self):
        corners = dict(
            sorted(self.nodes.items(), key=lambda x: len(x[1].connections))[:4]
        )
        return corners

    def dist(self, start: Light, target: Light):
        queue = deque([(start, 0)])
        visited = {start.id}
        while queue:
            node, dist = queue.popleft()
            if node == target:
                return dist
            for neighbor in node.connections:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((self.nodes[neighbor], dist + 1))
        raise Exception("couldn't reachit")

    def get_center_node(self):
        corners = self.corners()
        candidates = set(self.nodes) - set(corners)
        for idx, c in enumerate(candidates):
            # print(f"Searched {idx}, {idx/len(candidates)}")
            dist = "unset"
            is_center = True
            for corner in corners:
                d_to_c = self.dist(self.nodes[c], self.nodes[corner])
                if dist == "unset":
                    dist = d_to_c
                    continue
                if d_to_c != dist:
                    is_center = False
                    break  # can't be center
            if is_center:
                return c


def list_or_val(val: str) -> list:
    try:
        return val.split(",")
    except:
        return [val]


def process_input(pth: Path) -> list[tuple[str, list]]:
    with open(pth) as fin:
        lines = fin.read().splitlines()
        id_cons = [l.split("-") for l in lines]
        return [(v[0], list_or_val(v[1])) for v in id_cons]


# tried to adapt triangulation in manhatten distance, but this
# didn't work. Only narrows it down to a line
def construct_pos_for(
    grid: Grid, node: Light, seeds: list[tuple[str, tuple]]
) -> list[tuple]:
    anchors: list[tuple[tuple[int, int], int]] = []
    for seed_id, seed_pos in seeds:
        dist = grid.dist(node, grid.nodes[seed_id])
        anchors.append((seed_pos, dist))
    print(anchors)
    u_min, u_max = -100, 100000
    v_min, v_max = -100, 100000
    for (x, y), d in anchors:
        u, v = x + y, x - y
        u_min = max(u_min, u - d)
        u_max = min(u_max, u + d)
        v_min = max(v_min, v - d)
        v_max = min(v_max, v + d)
    if u_min > u_max or v_min > v_max:
        raise Exception("no intersection")

    candidates_uv = [(u_min, v_min), (u_min, v_max), (u_max, v_min), (u_max, v_max)]
    valid_points = []
    for u, v in candidates_uv:
        x = (u + v) / 2
        y = (u - v) / 2
        if all(abs(x - ax) + abs(y - ay) == d for (ax, ay), d in anchors):
            valid_points.append((int(x), int(y)))
    return valid_points


if __name__ == "__main__":
    test = process_input(Path("day6/data/puzzle.txt"))
    # print(test)
    grid = Grid()
    for light_id, light_connections in test:
        grid.add(light_id, light_connections)
    # print("grid", grid)
    # print("n_nodes", len(grid.nodes))
    corners = grid.corners()
    # print("corners", corners)
    # # for corner_id, corner in grid.corners().items():
    # #     for node_id, node in grid.nodes.items():
    # #         print(f"{node_id} to {corner_id}: {grid.dist(node,corner)}")
    # # print(grid.get_center_node())
    seeds = [("1", (47, 30)), ("2", (29, 59)), ("3", (56, 35))]
    # print("pos", construct_pos_for(grid, grid.nodes["2026"], seeds))
    # # can't assume grid is at 0,0
    # corner_pos_candidates: dict[str, list[tuple]] = {k: [] for k in corners.keys()}
    # for seed_id, seed_pos in seeds:
    #     target_dist = sum(seed_pos)
    #     print(target_dist)
    #     for corner in corners:
    #         dist = grid.dist(grid.nodes[seed_id], grid.nodes[corner])
    #         pos = construct_pos_for(grid, grid.nodes[corner], seeds)
    #         # print(seed_id, corner, dist, dist == target_dist)
    #         print(seed_pos, "is", dist, "from", corner)
    #         print("prospective corner pos: ", pos)
    #         corner_pos_candidates[corner] += pos

    # print(corner_pos_candidates)
    # seed_dists = [
    #     grid.dist(grid.nodes["2026"], grid.nodes[seed_id])
    #     for seed_id, seed_pos in seeds
    # ]
    # seeds_with_dists = list(zip(seeds, seed_dists))
    # for x in range(100):
    #     for y in range(100):
    #         is_valid = True
    #         for (seed_id, (seed_x, seed_y)), seed_d in seeds_with_dists:
    #             # print(seed_x, seed_y, x, y)
    #             dist = abs(seed_x - x) + abs(seed_y - y)
    #             # print(dist, seed_d, dist == seed_d)
    #             if dist != seed_d:
    #                 is_valid = False
    #                 break
    #         if is_valid:
    #             print("FOUND THE GOLDEN TICKET")
    #             print(x, y)
    #             break

    side_len = math.isqrt(len(grid.nodes))

    def steps_between(id_a: str, id_b: str) -> int:
        return grid.dist(grid.nodes[id_a], grid.nodes[id_b])

    # build arbitrary grid assuming first corner is 0,0
    corner_ids = list(grid.corners())
    origin_corner = corner_ids[0]
    adjacent_corner = next(
        c for c in corner_ids[1:] if steps_between(origin_corner, c) == side_len - 1
    )

    @cache
    def grid_coords(light_id: str) -> tuple[int, int]:
        from_origin = steps_between(light_id, origin_corner)  # = row + col
        from_adjacent = steps_between(
            light_id, adjacent_corner
        )  # = row + (side_len - 1 - col)
        row = (from_origin + from_adjacent - (side_len - 1)) // 2
        col = (from_origin - from_adjacent + (side_len - 1)) // 2
        return row, col

    # look for rotation and reflection
    ORIENTATIONS = [
        ((1, 0), (0, 1)),
        ((0, -1), (1, 0)),
        ((-1, 0), (0, -1)),
        ((0, 1), (-1, 0)),
        ((1, 0), (0, -1)),
        ((-1, 0), (0, 1)),
        ((0, 1), (1, 0)),
        ((0, -1), (-1, 0)),
    ]

    def orient(matrix, point):
        (a, b), (c, d) = matrix
        x, y = point
        return (a * x + b * y, c * x + d * y)

    def to_world(light_id: str, matrix, offset) -> tuple[int, int]:
        x, y = orient(matrix, grid_coords(light_id))
        return (x + offset[0], y + offset[1])

    def fit_orientation(anchors):
        # just test all 8 options
        ref_id, (ref_x, ref_y) = anchors[0]
        for matrix in ORIENTATIONS:
            x, y = orient(matrix, grid_coords(ref_id))
            offset = (
                ref_x - x,
                ref_y - y,
            )
            if all(
                to_world(anchor_id, matrix, offset) == pos for anchor_id, pos in anchors
            ):
                return matrix, offset
        raise ValueError("no orientation places all anchors correctly")

    matrix, offset = fit_orientation(seeds)
    print(to_world("2026", matrix, offset))
