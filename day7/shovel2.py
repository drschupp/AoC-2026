from pathlib import Path
from typing import Literal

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


class Proposition:
    def __init__(
        self,
        object_name,
        position: Tpos | None = None,
        # shift: Tpos | None = None,
        references: list[TReference] = [],
    ):
        self.name = object_name
        self.position = position
        # self.shift = shift
        self.references = references
        # self.is_resolved = self.position is not None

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
            return Proposition.add_pos(pos1, pos2)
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
                    ref.direction,
                )

        except Exception as e:
            print(e)
            return None

    def resolve_position(self, props: dict[str, Proposition]) -> Tpos:
        # already resolved
        if self.position is not None:
            return self.position

        for ref in self.references:
            attempt = self.try_resolve(props, ref)
            if attempt is not None:
                return attempt
        # shift relative
        # if (
        #     next((ref for ref in self.references if isinstance(ref, ShiftRef)), None)
        #     is not None
        # ):
        #     ref = props[self.references[0]]
        #     self.position = self.add_pos(ref.resolve_position(props), self.shift)
        #     return self.position

        # # relative between
        # if self.position is None and self.shift is None:
        #     ref1 = props[self.references[0]]
        #     ref2 = props[self.references[1]]
        #     self.position = self.pos_between(
        #         ref1.resolve_position(props), ref2.resolve_position(props)
        #     )
        #     return self.position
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
                if refname in props:
                    props[refname].references.append(ref.invert(name))
                else:
                    props[refname] = Proposition(refname, None, [ref.invert(name)])
            case [name, "is", "between", ref1, "and", ref2]:
                ref = BetweenRef(ref1, ref2)
                if name in props:
                    props[name].references.append(ref)
                else:
                    props[name] = Proposition(name, None, [ref])
                reverse1 = ExtendRef(name, ref2, "neg")
                reverse2 = ExtendRef(ref1, name, "pos")
                if ref1 in props:
                    props[ref1].references.append(reverse1)
                else:
                    props[ref1] = Proposition(ref1, None, [reverse1])
                if ref2 in props:
                    props[ref2].references.append(reverse2)
                else:
                    props[ref2] = Proposition(ref2, None, [reverse2])
    return props


if __name__ == "__main__":
    test = parse_input(process_input(Path("day7/data/puzzle.txt")))
    print(test["X"].resolve_position(test))
    # [prop.resolve_position(test) for prop in test.values()]

    # # everything is resolved, where is the X?
    # # assuming AB intersects CD
    # def makes_X(A: Tpos, B: Tpos, C: Tpos, D: Tpos) -> bool:
    #     if A[1] == D[1] and A[0] == C[0] and C[1] == B[1] and B[0] == D[0]:
    #         return True
    #     return False

    # for propA in test.values():
    #     for propB in test.values():
    #         for propC in test.values():
    #             for propD in test.values():
    #                 if any(
    #                     [
    #                         propA == propB,
    #                         propB == propC,
    #                         propA == propC,
    #                         propC == propD,
    #                         propD == propA,
    #                         propD == propB,
    #                     ]
    #                 ):
    #                     pass
    #                 else:
    #                     if makes_X(
    #                         propA.position,
    #                         propB.position,
    #                         propC.position,
    #                         propD.position,
    #                     ):
    #                         print(propA, propB, propC, propD)
