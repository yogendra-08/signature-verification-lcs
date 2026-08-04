from typing import Tuple
import numpy as np


def image_to_binary_matrix(img: np.ndarray) -> np.ndarray:
    """Convert binary image (0/255) to matrix of 0/1 where 1 represents ink.

    Expects image where foreground is 0 or 255.
    """
    if img.dtype != np.uint8:
        img = img.astype(np.uint8)
    # treat darker pixels as ink
    mat = np.where(img < 128, 1, 0).astype(np.uint8)
    return mat
