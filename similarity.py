from typing import Tuple
from lcs import lcs_length


def similarity_percentage(a: str, b: str) -> float:
    if not a and not b:
        return 100.0
    l = lcs_length(a, b)
    denom = max(len(a), len(b))
    if denom == 0:
        return 100.0
    return (l / denom) * 100.0
