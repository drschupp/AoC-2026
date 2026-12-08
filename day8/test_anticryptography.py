import pytest
from day8.anticryptography import (
    get_anticryptographic_password,
    get_anticryptographic_password_fast,
)


def test_get_anticryptographic_password():
    seed = "abcde"
    start = 60
    length = 8

    password = get_anticryptographic_password(seed, start, length)

    assert password == "dceacbed"


def test_get_anticryptographic_password_fast():
    seed = "abcde"
    start = 60
    length = 8

    password = get_anticryptographic_password_fast(seed, start, length)

    assert password == "dceacbed"
