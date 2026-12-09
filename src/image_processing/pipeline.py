"""Signature preprocessing pipeline (OpenCV + NumPy)."""
from __future__ import annotations

import os
from dataclasses import dataclass
import cv2
import numpy as np

SUPPORTED_EXT = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp")
MIN_SIDE, MAX_SIDE = 20, 10000
CANVAS_W, CANVAS_H = 512, 256        # consistent working size
MATRIX_W, MATRIX_H = 128, 48         # comparison matrix size
BLUR_KERNEL = (5, 5)


class ImageValidationError(ValueError):
    """Raised for unreadable / unsupported / unusable images."""


@dataclass
class Stages:
    original: np.ndarray   # BGR
    gray: np.ndarray
    resized: np.ndarray    # gray, fitted + padded to CANVAS
    blurred: np.ndarray
    binary: np.ndarray     # ink = 255 on black
    cropped: np.ndarray    # binary cropped to the signature
    matrix: np.ndarray     # 0/1 matrix MATRIX_H x MATRIX_W
    ink_ratio: float


def load_image(path: str) -> np.ndarray:
    """Load and validate an image file; returns a BGR uint8 array."""
    if not path or not os.path.isfile(path):
        raise ImageValidationError("File not found.")
    if os.path.splitext(path)[1].lower() not in SUPPORTED_EXT:
        raise ImageValidationError(
            "Unsupported file type. Use: " + ", ".join(SUPPORTED_EXT))
    if os.path.getsize(path) == 0:
        raise ImageValidationError("File is empty.")
    try:
        data = np.fromfile(path, dtype=np.uint8)      # works with unicode paths
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    except Exception as exc:                          # pragma: no cover
        raise ImageValidationError(f"Could not read image: {exc}") from exc
    if img is None:
        raise ImageValidationError("File is not a valid image (corrupt or wrong format).")
    h, w = img.shape[:2]
    if min(h, w) < MIN_SIDE:
        raise ImageValidationError(f"Image too small ({w}x{h}); minimum side is {MIN_SIDE}px.")
    if max(h, w) > MAX_SIDE:
        raise ImageValidationError(f"Image too large ({w}x{h}); maximum side is {MAX_SIDE}px.")
    return img


def _fit_and_pad(gray: np.ndarray) -> np.ndarray:
    """Resize keeping aspect ratio, pad with white to the fixed canvas."""
    h, w = gray.shape
    scale = min(CANVAS_W / w, CANVAS_H / h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    interp = cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC
    small = cv2.resize(gray, (nw, nh), interpolation=interp)
    canvas = np.full((CANVAS_H, CANVAS_W), 255, np.uint8)
    y, x = (CANVAS_H - nh) // 2, (CANVAS_W - nw) // 2
    canvas[y:y + nh, x:x + nw] = small
    return canvas


def preprocess(img: np.ndarray) -> Stages:
    """Run every stage; raises ImageValidationError if no signature is found."""
    if img is None or img.size == 0:
        raise ImageValidationError("Empty image.")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img.copy()
    if float(gray.std()) < 2.0:
        raise ImageValidationError("Image is blank (no signature strokes detected).")

    # Normalise polarity: signature should be darker than its background.
    border = np.concatenate([gray[0], gray[-1], gray[:, 0], gray[:, -1]])
    if np.median(border) < 110:
        gray = 255 - gray

    resized = _fit_and_pad(gray)
    blurred = cv2.GaussianBlur(resized, BLUR_KERNEL, 0)
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    ys, xs = np.where(binary > 0)
    ink_ratio = len(ys) / binary.size
    if len(ys) < 30 or ink_ratio < 0.0005:
        raise ImageValidationError("No signature strokes detected after thresholding.")
    pad = 4
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, binary.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, binary.shape[1])
    cropped = binary[y0:y1, x0:x1]

    small = cv2.resize(cropped, (MATRIX_W, MATRIX_H), interpolation=cv2.INTER_AREA)
    matrix = (small > 40).astype(np.uint8)

    matrix = cv2.dilate(matrix, np.ones((3, 3), np.uint8))
    if matrix.sum() == 0:
        raise ImageValidationError("Signature too faint to compare.")
    return Stages(img, gray, resized, blurred, binary, cropped, matrix, ink_ratio)
