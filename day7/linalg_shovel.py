from collections import defaultdict
from pathlib import Path
from typing import Literal
import numpy as np

Tpos = tuple[int, int]


class ShiftRef:
    def __init__(self, shift: Tpos, ref: str):
        self.shift = shift
        self.ref = ref

    def invert(self, ref) -> ShiftRef:
        return ShiftRef((self.shift[0] * -1, self.shift[1] * -1), ref)


class BetweenRef:
    def __init__(self, ref1: str, ref2: str):
        self.ref1 = ref1
        self.ref2 = ref2


class ExtendRef:
    def __init__(self, ref1: str, ref2: str, direction: Literal["pos", "neg"]):
        self.ref1 = ref1
        self.ref2 = ref2
        self.direction = direction


TReference = ShiftRef | BetweenRef | ExtendRef

bigcounter = 0


class Proposition:
    def __init__(
        self,
        object_name,
        position: Tpos | None = None,
        # shift: Tpos | None = None,
        references: list[TReference] | None = None,
    ):
        self.name = object_name
        self.position = position
        # self.shift = shift
        self.references = references if references is not None else []
        # self.is_resolved = self.position is not None
        self.visiting = False

    @staticmethod
    def pos_between(pos1: Tpos, pos2: Tpos) -> Tpos:
        return int((pos1[0] + pos2[0]) / 2), int((pos1[1] + pos2[1]) / 2)

    @staticmethod
    def add_pos(pos1: Tpos, pos2: Tpos) -> Tpos:
        return int(pos1[0] + pos2[0]), int(pos1[1] + pos2[1])

    @staticmethod
    def sub_pos(pos1: Tpos, pos2: Tpos) -> Tpos:
        return int(pos1[0] - pos2[0]), int(pos1[1] - pos2[1])

    @staticmethod
    def extend_pos(pos1: Tpos, pos2: Tpos, direction: Literal["pos", "neg"]) -> Tpos:
        if direction == "pos":
            diff = Proposition.sub_pos(pos2, pos1)
            return Proposition.add_pos(pos2, diff)
        elif direction == "neg":
            diff = Proposition.sub_pos(pos1, pos2)
            return Proposition.add_pos(pos1, diff)
        raise Exception("couldn't extend")

    def try_resolve(
        self, props: dict[str, Proposition], ref: TReference
    ) -> Tpos | None:
        try:
            if isinstance(ref, ShiftRef):
                other = props[ref.ref]
                self.position = self.add_pos(other.resolve_position(props), ref.shift)
                return self.position
            if isinstance(ref, BetweenRef):
                other1 = props[ref.ref1]
                other2 = props[ref.ref2]
                self.position = self.pos_between(
                    other1.resolve_position(props), other2.resolve_position(props)
                )
                return self.position
            if isinstance(ref, ExtendRef):
                other1 = props[ref.ref1]
                other2 = props[ref.ref2]
                self.position = self.extend_pos(
                    other1.resolve_position(props),
                    other2.resolve_position(props),
                    ref.direction,  # type: ignore
                )
                return self.position

        except Exception as e:
            print(e)
            return None

    def resolve_position(self, props: dict[str, Proposition]) -> Tpos:
        global bigcounter
        bigcounter += 1
        if self.position is not None:
            return self.position

        if self.visiting:
            raise Exception(f"visiting {self.name}")
        self.visiting = True
        try:
            for ref in self.references:
                attempt = self.try_resolve(props, ref)
                if attempt is not None:
                    return attempt
        finally:
            self.visiting = False
        raise Exception("MISSED CASE")

    def __repr__(self):
        return f"{self.name} is at {self.position}"


def process_input(pth: Path) -> list[str]:
    with open(pth) as fin:
        return fin.read().splitlines()


def to_pos(raw: str) -> Tpos:
    x1, x2 = raw.split(",")
    # print(x1, x2)
    return (int(x1), int(x2))


def parse_input(raw: list[str]) -> dict[str, Proposition]:
    props: dict[str, Proposition] = {}
    for entry in raw:
        match entry.split(" "):
            case [name, "is", "at", pos]:
                if name in props:
                    props[name].position = to_pos(pos)
                else:
                    props[name] = Proposition(name, to_pos(pos))
            case [name, "is", shift, "from", refname]:
                ref = ShiftRef(to_pos(shift), refname)
                if name in props:
                    props[name].references.append(ref)
                else:
                    props[name] = Proposition(name, None, [ref])
            case [name, "is", "between", ref1, "and", ref2]:
                ref = BetweenRef(ref1, ref2)
                if name in props:
                    props[name].references.append(ref)
                else:
                    props[name] = Proposition(name, None, [ref])
    return props


# set up a system of equations
# A is constraints x names
# b is constraints x positions (or parts)
# sol is names x positions

# x is at C -> x=C
# A[i,x]=1 b[i]=C

# x is C from y -> x = y + C -> x-y = C
# A[i,x]=1 A[i,y] = -1 b[i]=C


# x is between y and z ->
# x = (y+z)/2 -> 2x - y - z = 0
# A[i,x]=2, A[i,y]=-1, A[i,z]=-1, b[i]=0
def solve_linalg(props: dict[str, Proposition]):
    names = set(props.keys())
    for p in props.values():
        for ref in p.references:
            if isinstance(ref, ShiftRef):
                names.add(ref.ref)
            else:
                names.add(ref.ref1)
                names.add(ref.ref2)
    idx = {n: i for i, n in enumerate(names)}
    n_constraints = sum(
        int((p.position is not None)) + len(p.references) for p in props.values()
    )
    A = np.zeros((n_constraints, len(idx)))
    b = np.zeros((n_constraints, 2))
    r = 0
    for prop_name, prop in props.items():
        if prop.position is not None:
            A[r, idx[prop_name]] = 1
            b[r] = prop.position
            r += 1
        for ref in prop.references:
            match ref:
                case ShiftRef():
                    A[r, idx[prop_name]] = 1
                    A[r, idx[ref.ref]] -= 1
                    b[r] = ref.shift
                case BetweenRef():
                    A[r, idx[prop_name]] = 2
                    A[r, idx[ref.ref1]] -= 1
                    A[r, idx[ref.ref2]] -= 1
            r += 1
    sol, residuals, rank, s = np.linalg.lstsq(A, b, rcond=None)
    print(np.sum(residuals))  # please be 0
    print(rank)  # should match rows in puzzle.txt
    return {n: tuple(int(v) for v in np.rint(sol[i])) for n, i in idx.items()}


if __name__ == "__main__":
    test = parse_input(process_input(Path("day7/data/puzzle.txt")))
    # print(len(test))
    print(test["SHOVEL"].resolve_position(test))
    print(bigcounter)
    print(solve_linalg(test)["X"])
