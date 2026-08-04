from lcs import lcs_length, lcs_string


def test_lcs_basic():
    a = "101010111"
    b = "10111011"
    assert lcs_length(a, b) == len(lcs_string(a, b))
