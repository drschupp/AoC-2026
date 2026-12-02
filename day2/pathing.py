def get_robot_travel_distance(program: str, road: str) -> int:
    road_template = road
    dists = []
    for inst in list(program):
        idx = road.find(inst)
        if idx == 0:
            # currently on this color, need to loop around
            idx = len(road_template)
        dists.append(idx)
        road = road[idx:]  # chop off the visited road
        if len(road) < len(road_template):
            # extend  to next loop if necessary
            road += road_template
    return sum(dists)


def roll_road(road_template: str, pos: str) -> str:
    pivot = road_template.find(pos) + 1
    # +1 here to show the road *ahead*
    return road_template[pivot:] + road_template[:pivot]


def get_longest_travel_distance(program: str, road_template: str) -> int:
    pos = "r"
    insts = list(program)
    updated_program = []
    dists = []
    while len(insts):
        # now I just care about the next single span
        road = roll_road(road_template, pos)
        for spot in road[::-1]:
            # just search backwards from the end
            if spot in insts:
                updated_program.append(spot)
                insts.remove(spot)
                dists.append(road.find(spot) + 1)
                # +1 here because of the shift in roll_road
                pos = spot
                break
    # print("".join(updated_program))
    return sum(dists)


if __name__ == "__main__":
    with open("day2/data/puzzle.txt") as fin:
        puzzle_input = fin.read()
        print(get_robot_travel_distance(puzzle_input, "roygbv"))
        print(get_longest_travel_distance(puzzle_input, "roygbv"))
