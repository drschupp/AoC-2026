import re
from pathlib import Path


def test_instruction(barcode: str, instruction: str) -> bool:
    barcode_length = len(barcode)
    inst = ""
    while len(inst) < barcode_length:
        inst += instruction
    inst = inst[:barcode_length]
    pattern = barcode.replace("?", ".")
    return re.match(pattern, inst) is not None


def get_candidates(barcode: str, vocabulary: set) -> str:
    # trivial cases
    if vocabulary == set():
        return "r"
    elif len(vocabulary) == 1:
        return list(vocabulary)[0]

    # break it up into equal segments, see if we can make
    # the characters line up. we can pad the end, but not
    # the beginning
    for pivot_length in range(2, len(barcode) + 1):
        dangles = len(barcode) % pivot_length
        t_barcode = barcode + "?" * (pivot_length - dangles)
        sets = [
            t_barcode[i : i + pivot_length]
            for i in range(0, len(t_barcode), pivot_length)
        ]
        soln = ""
        viable = True
        for idx in range(pivot_length):
            vocab = set([s[idx] for s in sets]) - set("?")
            if len(vocab) == 0:
                soln += "r"  # arbitrarily chosen
            elif len(vocab) == 1:
                soln += list(vocab)[0]
            else:
                # not viable
                viable = False
                break
        if viable:
            return soln

    raise NotImplemented  # ¯\_(ツ)_/¯


def get_shortest_instruction(barcode: str) -> str:
    vocabulary = set(barcode) - set("?")
    candidate = get_candidates(barcode, vocabulary)
    is_valid = test_instruction(barcode, candidate)
    if is_valid:
        return candidate
    raise NotImplemented


def get_number_of_instructions(barcode: str) -> int:
    return len(get_shortest_instruction(barcode))


def process_input(pth: Path) -> list[str]:
    with open(pth) as fin:
        lines = fin.read().splitlines()
        return lines


def get_total_number_of_instructions(pth: Path) -> int:
    samples = process_input(pth)
    n_inst = 0
    for samp in samples:
        n_inst += get_number_of_instructions(samp)
    return n_inst


def process_long_input(pth: Path) -> str:
    with open(pth) as fin:
        raw = fin.read()
        return raw.replace("\n", "")


if __name__ == "__main__":
    print(get_total_number_of_instructions(Path("day4/data/puzzle.txt")))
    long_input = process_long_input(Path("day4/data/puzzle.txt"))
    print(get_number_of_instructions(long_input))
