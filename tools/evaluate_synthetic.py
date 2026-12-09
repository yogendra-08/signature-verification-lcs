"""Measure genuine/forged separation on a larger SYNTHETIC set (not real signatures)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sample_signatures import make
from src.image_processing.pipeline import preprocess
from src.algorithms.lcs import lcs_similarity

M = lambda img: preprocess(img).matrix
ref = M(make("Y Bhange", 1, 0, 0.6))
gen = [lcs_similarity(ref, M(make("Y Bhange", s, 0, 0.6))).percent for s in range(100, 140)]
forg = [lcs_similarity(ref, M(make(n, s, f, 0.6))).percent
        for n in ["A Kumar", "S Patil", "Mohan R", "Rahul", "Dev Joshi"] for s in range(100, 108) for f in (0, 1)][:40]
print(f"genuine: mean {np.mean(gen):.1f}  min {min(gen):.1f}  max {max(gen):.1f}")
print(f"forged : mean {np.mean(forg):.1f}  min {min(forg):.1f}  max {max(forg):.1f}")
for t in (80, 82, 84, 85, 86, 88, 90):
    fa = np.mean(np.array(gen) >= t); fr = np.mean(np.array(forg) >= t)
    print(f"threshold {t}: genuine accepted {fa*100:.0f}%  forged wrongly accepted {fr*100:.0f}%")
