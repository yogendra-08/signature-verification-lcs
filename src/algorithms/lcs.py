"""Longest Common Subsequence (LCS) similarity for binary signature matrices.

Two implementations are provided:

* ``lcs_length_dp``      - textbook O(n*m) dynamic programming (reference / tests).
* ``lcs_length_bitparallel`` - exact LCS using the bit-vector algorithm of
  Hyyro (2004) with Python big integers. Same result, far faster, which keeps
  the GUI responsive.

``lcs_similarity`` compares two binary matrices row by row: every row of the
reference is matched against the same row of the test image, the per-row LCS
lengths are summed and divided by the total row length.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Sequence
import numpy as np


def lcs_length_dp(a: Sequence[int], b: Sequence[int]) -> int:
    """Classic dynamic-programming LCS length (two rolling rows)."""
    if len(a) == 0 or len(b) == 0:
        return 0
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0] * (len(b) + 1)
        for j, y in enumerate(b, start=1):
            cur[j] = prev[j - 1] + 1 if x == y else max(prev[j], cur[j - 1])
        prev = cur
    return prev[-1]


def lcs_length_bitparallel(a: Sequence[int], b: Sequence[int]) -> int:
    """Exact LCS length using bit-parallel computation (Hyyro)."""
    n = len(a)
    if n == 0 or len(b) == 0:
        return 0
    masks: dict = {}
    for i, sym in enumerate(a):
        masks[int(sym)] = masks.get(int(sym), 0) | (1 << i)
    full = (1 << n) - 1
    v = full
    for sym in b:
        m = masks.get(int(sym), 0)
        u = v & m
        v = ((v + u) | (v - u)) & full
    return n - bin(v).count("1")


@dataclass
class LCSResult:
    similarity: float            # 0..1
    lcs_total: int
    length_total: int
    row_scores: List[float] = field(default_factory=list)

    @property
    def percent(self) -> float:
        return round(self.similarity * 100.0, 2)


def _directional(ref: np.ndarray, test: np.ndarray):
    total_lcs = total_len = 0
    scores: List[float] = []
    for r_row, t_row in zip(ref, test):
        length = max(len(r_row), len(t_row))
        lcs = lcs_length_bitparallel(r_row, t_row)
        total_lcs += lcs
        total_len += length
        scores.append(lcs / length if length else 0.0)
    return total_lcs, total_len, scores


def lcs_similarity(ref: np.ndarray, test: np.ndarray) -> LCSResult:
    """LCS similarity between two binary (0/1) matrices of equal shape.

    Every row (and every column) of the reference is matched against the same
    row (column) of the test matrix. Per direction: sum(LCS) / sum(length).
    The final similarity is the mean of the row-wise and column-wise scores.
    """
    if ref is None or test is None:
        raise ValueError("Both binary matrices are required.")
    if ref.ndim != 2 or test.ndim != 2:
        raise ValueError("Binary matrices must be 2-D.")
    if ref.shape != test.shape:
        raise ValueError(f"Matrix shapes differ: {ref.shape} vs {test.shape}.")
    if ref.size == 0:
        raise ValueError("Binary matrices are empty.")

    r_lcs, r_len, rows = _directional(ref, test)
    c_lcs, c_len, _ = _directional(ref.T, test.T)
    row_sim = r_lcs / r_len if r_len else 0.0          # guards division by zero
    col_sim = c_lcs / c_len if c_len else 0.0
    return LCSResult((row_sim + col_sim) / 2, r_lcs + c_lcs, r_len + c_len, rows)
