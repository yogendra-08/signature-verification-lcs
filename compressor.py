from typing import Tuple, List
import numpy as np


def remove_empty_rows_cols(mat: np.ndarray) -> np.ndarray:
    # remove rows that are all zeros and columns that are all zeros
    row_mask = np.any(mat != 0, axis=1)
    col_mask = np.any(mat != 0, axis=0)
    return mat[row_mask][:, col_mask]


def rle_encode_row(row: np.ndarray) -> List[Tuple[int, int]]:
    if row.size == 0:
        return []
    runs = []
    current = row[0]
    length = 1
    for v in row[1:]:
        if v == current:
            length += 1
        else:
            runs.append((int(current), int(length)))
            current = v
            length = 1
    runs.append((int(current), int(length)))
    return runs


def rle_encode(mat: np.ndarray) -> List[List[Tuple[int, int]]]:
    return [rle_encode_row(r) for r in mat]
