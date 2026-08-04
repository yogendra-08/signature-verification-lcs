from typing import Tuple
from config import cfg
from similarity import similarity_percentage


def decide(sim: float) -> Tuple[str, bool]:
    genuine = sim >= cfg.similarity_threshold
    return ("Genuine Signature" if genuine else "Forged Signature", genuine)
