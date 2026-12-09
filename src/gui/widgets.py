"""Reusable GUI widgets."""
from __future__ import annotations
import customtkinter as ctk
import tkinter as tk
from ..utils import theme as T
from ..utils.helpers import fit_image, ctk_image


def panel(master, **kw) -> ctk.CTkFrame:
    kw.setdefault("fg_color", T.PANEL)
    kw.setdefault("corner_radius", 12)
    return ctk.CTkFrame(master, **kw)


def heading(master, text, size=13, color=T.TEXT, bold=True, **kw):
    return ctk.CTkLabel(master, text=text, text_color=color,
                        font=(T.FONT_FAMILY, size, "bold" if bold else "normal"), **kw)


def primary_button(master, text, command, width=150):
    return ctk.CTkButton(master, text=text, command=command, width=width, height=38,
                         fg_color=T.PURPLE, hover_color=T.PURPLE_HOVER, text_color="white",
                         font=(T.FONT_FAMILY, 13, "bold"), corner_radius=6)


def outline_button(master, text, command, width=120, color=T.TEXT):
    return ctk.CTkButton(master, text=text, command=command, width=width, height=38,
                         fg_color="transparent", hover_color=T.CARD, text_color=color,
                         border_width=1, border_color=T.GOLD_DIM,
                         font=(T.FONT_FAMILY, 13), corner_radius=6)


class ImageBox(ctk.CTkLabel):
    """Fixed-size image preview with a placeholder."""

    def __init__(self, master, size=(250, 125), bg=(255, 255, 255), placeholder="No image"):
        super().__init__(master, text=placeholder, text_color=T.MUTED, width=size[0], height=size[1],
                         fg_color=T.CARD_ALT, corner_radius=6, font=(T.FONT_FAMILY, 12))
        self.size, self.bg, self.placeholder = size, bg, placeholder
        self._img = None

    def show(self, arr, bg=None):
        pil = fit_image(arr, self.size, bg or self.bg)
        self._img = ctk_image(pil, self.size)
        self.configure(image=self._img, text="")

    def show_pil(self, pil):
        self._img = ctk_image(pil, self.size)
        self.configure(image=self._img, text="")

    def clear(self, text=None):
        self._img = None
        self.configure(image=None, text=text or self.placeholder)
        # CTkLabel keeps a stale image reference unless reset explicitly
        self._label.configure(image="")


class Gauge(tk.Canvas):
    """Similarity bar with a threshold marker."""

    def __init__(self, master, **kw):
        super().__init__(master, height=34, bg=T.CARD, highlightthickness=0, **kw)
        self.value = None
        self.threshold = 85.0
        self.bind("<Configure>", lambda e: self.redraw())

    def set(self, value, threshold):
        self.value, self.threshold = value, threshold
        self.redraw()

    def redraw(self):
        self.delete("all")
        w = max(self.winfo_width(), 40)
        x0, x1, y0, y1 = 8, w - 8, 14, 24
        self.create_rectangle(x0, y0, x1, y1, fill="#2A2A33", outline="")
        if self.value is not None:
            ok = self.value >= self.threshold
            xv = x0 + (x1 - x0) * max(0.0, min(self.value, 100.0)) / 100.0
            self.create_rectangle(x0, y0, xv, y1, fill=T.GREEN if ok else T.RED, outline="")
        xt = x0 + (x1 - x0) * self.threshold / 100.0
        self.create_line(xt, 8, xt, 30, fill=T.GOLD, width=2)
        self.create_text(xt, 4, text=f"threshold {self.threshold:.0f}%", fill=T.GOLD,
                         font=(T.FONT_FAMILY, 8))
