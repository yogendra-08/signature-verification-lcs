"""Preprocess view: shows real intermediate outputs for the selected image."""
from __future__ import annotations
import customtkinter as ctk
from ..utils import theme as T
from .widgets import panel, heading, ImageBox

STAGES = [("Original Image", "original", (255, 255, 255)),
          ("Grayscale", "gray", (255, 255, 255)),
          ("Resized (512x256, aspect kept)", "resized", (255, 255, 255)),
          ("Denoised / Gaussian Blur", "blurred", (255, 255, 255)),
          ("Binary Threshold (Otsu)", "binary", (0, 0, 0)),
          ("Cropped Signature", "cropped", (0, 0, 0))]


class PreprocessView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        ctk.CTkLabel(self, text="Preprocessing Pipeline", text_color=T.TEXT,
                     font=(T.SERIF, 24, "bold")).grid(row=0, column=0, sticky="w", padx=4)
        ctk.CTkLabel(self, text="Every image below is a real intermediate output of the selected signature.",
                     text_color=T.MUTED, font=(T.FONT_FAMILY, 12)).grid(row=1, column=0, sticky="w", padx=4)
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=2, column=0, sticky="w", pady=8)
        ctk.CTkLabel(top, text="Signature:", text_color=T.MUTED).pack(side="left", padx=(4, 8))
        self.selector = ctk.CTkSegmentedButton(top, values=["Reference", "Test"], command=lambda v: self.refresh(),
                                               selected_color=T.PURPLE, selected_hover_color=T.PURPLE_HOVER,
                                               unselected_color=T.CARD, fg_color=T.CARD)
        self.selector.set("Reference")
        self.selector.pack(side="left")
        self.info = ctk.CTkLabel(top, text="", text_color=T.MUTED, font=(T.FONT_FAMILY, 11))
        self.info.pack(side="left", padx=14)
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.grid(row=3, column=0, sticky="nsew")
        self.grid_columnconfigure(0, weight=1)
        self.boxes = {}
        for i, (title, key, bg) in enumerate(STAGES):
            grid.grid_columnconfigure(i % 3, weight=1, uniform="p")
            card = panel(grid)
            card.grid(row=i // 3, column=i % 3, padx=5, pady=5, sticky="nsew")
            heading(card, f"{i + 1}. {title}", 12).pack(anchor="w", padx=12, pady=(8, 4))
            box = ImageBox(card, (270, 135), bg, "No image loaded")
            box.pack(padx=12, pady=(0, 12))
            self.boxes[key] = (box, bg)

    def refresh(self):
        which = self.selector.get()
        st = self.app.model.ref_stages if which == "Reference" else self.app.model.test_stages
        if st is None:
            for box, _ in self.boxes.values():
                box.clear(f"Load a {which.lower()} signature\nin the Verify view")
            self.info.configure(text="")
            return
        for key, (box, bg) in self.boxes.items():
            box.show(getattr(st, key), bg)
        h, w = st.original.shape[:2]
        self.info.configure(text=f"Original {w}x{h}px  •  ink coverage {st.ink_ratio * 100:.1f}%  •  "
                                 f"comparison matrix {st.matrix.shape[1]}x{st.matrix.shape[0]}")
