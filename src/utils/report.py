"""Export a verification result as JSON or as a PNG report."""
from __future__ import annotations
import json, os
from datetime import datetime
from PIL import Image, ImageDraw
from .helpers import fit_image


def save_report(path, ref_name, test_name, ref_stages, test_stages, result) -> str:
    ext = os.path.splitext(path)[1].lower()
    data = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "reference_image": ref_name, "test_image": test_name,
        "similarity_percent": result.similarity_pct,
        "threshold_percent": result.threshold_pct,
        "decision": result.decision,
        "lcs_total": result.lcs_total, "length_total": result.length_total,
        "disclaimer": "Educational prototype - not a production biometric system.",
    }
    if ext == ".json":
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return path
    if ext not in (".png", ".jpg", ".jpeg"):
        path += ".png"
    W, H = 900, 560
    img = Image.new("RGB", (W, H), (14, 14, 18))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 9, H - 9], outline=(210, 174, 109), width=2)
    d.text((30, 24), "Signature Verification System - Result", fill=(243, 241, 234))
    boxes = [(ref_stages.original, "Reference: " + ref_name, (255, 255, 255)),
             (test_stages.original, "Test: " + test_name, (255, 255, 255)),
             (ref_stages.cropped, "Reference (binary)", (0, 0, 0)),
             (test_stages.cropped, "Test (binary)", (0, 0, 0))]
    for i, (arr, label, bg) in enumerate(boxes):
        x, y = 30 + (i % 2) * 330, 60 + (i // 2) * 200
        img.paste(fit_image(arr, (310, 160), bg), (x, y + 18))
        d.text((x, y), label[:48], fill=(155, 153, 166))
    colour = (50, 194, 122) if result.is_genuine else (232, 84, 92)
    d.text((700, 90), result.decision.upper(), fill=colour)
    d.text((700, 120), f"Similarity (LCS): {result.similarity_pct:.2f}%", fill=(243, 241, 234))
    d.text((700, 145), f"Threshold: {result.threshold_pct:.1f}%", fill=(243, 241, 234))
    d.text((30, H - 40), "Educational prototype - not a production-grade biometric authentication system.",
           fill=(155, 153, 166))
    img.save(path)
    return path
