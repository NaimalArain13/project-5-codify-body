from math_util import average


def test_average_two_numbers():
    assert average([2, 4]) == 3


def test_average_single_number():
    assert average([5]) == 5


def test_average_three_numbers():
    assert average([1, 2, 3]) == 2
