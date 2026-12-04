from pathlib import Path
from os import listdir
from typing import Tuple, Generator


def process_input(dir: Path) -> list[list[str]]:
    with open(dir) as fin:
        return [list(line) for line in fin.read().splitlines()]


def get_test_samples(dir: Path) -> Generator[Tuple[int, str, list]]:
    files = listdir(dir)
    for f in files:
        match f.split("."):
            case [squares, id, "txt"]:
                yield (
                    int(squares),
                    id,
                    process_input(dir / f),
                )


def is_tree(char: str) -> bool:
    return char == "#"


def check_board_for_square_at(board: list[list[str]], pos: tuple, size: int) -> bool:
    try:
        return (
            is_tree(board[pos[0]][pos[1]])
            and is_tree(board[pos[0]][pos[1] + size])
            and is_tree(board[pos[0] + size][pos[1]])
            and is_tree(board[pos[0] + size][pos[1] + size])
        )
    except:
        # index error probably
        pass
    return False


def find_all_squares(board: list[list[str]]) -> int:
    squares = 0
    for row_id, row in enumerate(board):
        for col_id, col in enumerate(row):
            if is_tree(col):
                for width, col2 in enumerate(row[col_id + 1 :]):
                    if is_tree(col2):
                        if check_board_for_square_at(
                            board, (row_id, col_id), width + 1
                        ):
                            squares += 1
    return squares


def check_board_for_square_rot(
    board: list[list[str]], pos: tuple[int, int], xdelt: int, ydelt: int
) -> bool:
    try:
        if (pos[1] - ydelt) < 0:
            # no accidental wraparounds
            return False
        return (
            is_tree(board[pos[0]][pos[1]])
            and is_tree(board[pos[0] + ydelt][pos[1] + xdelt])
            and is_tree(board[pos[0] + xdelt][pos[1] - ydelt])
            and is_tree(board[pos[0] + xdelt + ydelt][pos[1] + xdelt - ydelt])
        )
    except:
        # index error probably
        pass
    return False


def find_all_squares_with_rotation(board: list[list[str]]) -> int:
    squares = 0
    for row_id, row in enumerate(board):
        for col_id, col in enumerate(row):
            if is_tree(col):
                for ydelt, rowt in enumerate(board[row_id:]):
                    for xdelt, colt in enumerate(rowt[col_id:]):
                        if is_tree(colt) and xdelt != 0:
                            if check_board_for_square_rot(
                                board, (row_id, col_id), xdelt, ydelt
                            ):
                                squares += 1
    return squares


if __name__ == "__main__":
    test_board = process_input(Path("day3/data/puzzle.txt"))
    print("part_1", find_all_squares(test_board))
    print("part_2", find_all_squares_with_rotation(test_board))
