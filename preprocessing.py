from typing import Tuple
import cv2
import numpy as np

from config import cfg


def load_image(path: str) -> np.ndarray:
    img = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(f"Image not found: {path}")
    return img


def preprocess_image(img: np.ndarray) -> np.ndarray:
    """Convert to grayscale, resize, blur, threshold, and crop borders.

    Returns a binary image (0 white, 255 black).
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (cfg.image_width, cfg.image_height))
    blurred = cv2.GaussianBlur(resized, cfg.blur_kernel, 0)
    _, th = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # remove white borders
    coords = cv2.findNonZero(255 - th)
    if coords is not None:
        x, y, w, h = cv2.boundingRect(coords)
        cropped = th[y : y + h, x : x + w]
    else:
        cropped = th

    # normalize to exact size to keep consistency
    final = cv2.resize(cropped, (cfg.image_width, cfg.image_height))
    return final


def save_image(path: str, img: np.ndarray) -> None:
    cv2.imwrite(path, img)
