from time import perf_counter
from math import sqrt, ceil, isqrt


def extend_seed(seed: str, target_length: int) -> str:
    idx = 0
    N = idx + 1
    out = seed
    start_time = perf_counter()
    last_time = 1
    while len(out) < target_length:
        slice = out[idx : idx + N]
        # print(slice)
        out += slice[::-1]
        idx += 1
        N = idx + 1
        # print(out)
        if (idx % 100) == 0:
            # print(len(out) / target_length)
            end_time = perf_counter()
            time_since = end_time - start_time
            print(len(out) / target_length, time_since / last_time)
            last_time = time_since

    return out


def extend_seed_test(seed: str, target_length: int):
    idx = 0
    N = idx + 1
    out = seed
    out2 = list(seed)
    while len(out) < target_length:
        raw_idx = [str(x) for x in range(1, len(out) + 1)]
        slice = out[idx : idx + N]
        out += slice[::-1]
        slice2 = raw_idx[idx : idx + N]
        out2 += slice2[::-1]
        idx += 1
        N = idx + 1

    return out, out2


def get_block_number(seed_len: int, pos: int) -> int:
    idx = pos - seed_len
    return int(ceil((sqrt(1 + 8 * idx) - 1) / 2))


def get_anticryptographic_password(seed: str, start: int, length: int) -> str:
    bank = extend_seed(seed, start + length)
    print(bank)
    return bank[start - 1 : start - 1 + length]


def get_pointer(seed_len: int, pos: int, block_number: int) -> int:
    b_s = (block_number**2 - block_number) / 2 + 1
    idx = pos - seed_len
    pt = int(2 * block_number - 1 - (idx - b_s))
    return pt


def get_value_at_pos(seed: str, pos: int) -> str:
    pt = pos
    seedlen = len(seed)
    # print(pt)
    while pt > seedlen:
        pt = get_pointer(seedlen, pt, get_block_number(seedlen, pt))
    return seed[pt - 1]


def get_anticryptographic_password_fast(seed: str, start: int, length: int) -> str:
    sol = ""
    for i in range(start, start + length):
        sol += get_value_at_pos(seed, i)
    return sol


if __name__ == "__main__":
    seed = "bvprqkfh"
    start = 1316 + 100000000000000
    length = 16
    # print(get_value_at_pos(seed, 6))
    # extend = "".join([get_value_at_pos(seed, i) for i in range(6, 20)])
    # print(seed + extend)
    print(get_anticryptographic_password_fast(seed, start, length))
    # print(extend_seed_test(seed, 100))
    # for i in range(6, 20):
    #     print(get_block_number(5, i))
