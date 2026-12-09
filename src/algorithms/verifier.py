"""Verification service: preprocessed stages -> LCS similarity -> decision."""
from __future__ import annotations
import time
from dataclasses import dataclass
from .lcs import lcs_similarity

DEFAULT_THRESHOLD = 88.0   # percent


@dataclass
class VerificationResult:
    similarity_pct: float
    threshold_pct: float
    decision: str            # "Genuine" | "Forged"
    lcs_total: int
    length_total: int
    elapsed_ms: float

    @property
    def is_genuine(self) -> bool:
        return self.decision == "Genuine"


def decide(similarity_pct: float, threshold_pct: float) -> str:
    return "Genuine" if similarity_pct >= threshold_pct else "Forged"


def verify(ref_matrix, test_matrix, threshold_pct: float = DEFAULT_THRESHOLD) -> VerificationResult:
    if not 0.0 <= threshold_pct <= 100.0:
        raise ValueError("Threshold must be between 0 and 100.")
    t0 = time.perf_counter()
    res = lcs_similarity(ref_matrix, test_matrix)
    pct = res.percent
    return VerificationResult(pct, float(threshold_pct), decide(pct, threshold_pct),
                              res.lcs_total, res.length_total,
                              (time.perf_counter() - t0) * 1000.0)
