from typing import List
import numpy as np


def matrix_to_binary_string(mat: np.ndarray) -> str:
    flat = mat.flatten()
    return ''.join(str(int(x)) for x in flat)


def matrix_to_runlength_string(mat: np.ndarray) -> str:
    # simple RLE to string for comparison
    parts = []
    flat = mat.flatten()
    if flat.size == 0:
        return ''
    current = flat[0]
    length = 1
    for v in flat[1:]:
        if v == current:
            length += 1
        else:
            parts.append(f"{int(current)}:{length}")
            current = v
            length = 1
    parts.append(f"{int(current)}:{length}")
    return '|'.join(parts)
