"""Small shared helpers (image conversion, paths)."""
from __future__ import annotations
import os, sys
import cv2
import numpy as np
from PIL import Image
import customtkinter as ctk


def app_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def asset_path(name: str) -> str:
    return os.path.join(app_root(), "assets", name)


def default_db_path() -> str:
    override = os.environ.get("SVS_DB")
    if override:
        return override
    folder = os.path.join(os.path.expanduser("~"), ".signature_verification_system")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "history.db")


def to_pil(arr: np.ndarray) -> Image.Image:
    if arr.ndim == 2:
        return Image.fromarray(arr).convert("RGB")
    return Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB))


def fit_image(arr: np.ndarray, size, bg=(255, 255, 255)) -> Image.Image:
    """Fit an array into `size` keeping aspect ratio, centred on a `bg` canvas."""
    img = to_pil(arr)
    w, h = size
    scale = min(w / img.width, h / img.height)
    nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
    img = img.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", (w, h), bg)
    canvas.paste(img, ((w - nw) // 2, (h - nh) // 2))
    return canvas


def ctk_image(pil: Image.Image, size) -> ctk.CTkImage:
    return ctk.CTkImage(light_image=pil, dark_image=pil, size=size)
