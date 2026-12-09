"""About view."""
import customtkinter as ctk
from ..utils import theme as T
from .widgets import panel, heading

SECTIONS = [
    ("Purpose & working principle",
     "Signature Verification System compares two handwritten signature images and estimates whether they "
     "likely belong to the same person. Both images go through an identical preprocessing pipeline, are turned "
     "into binary matrices, and are compared with the Longest Common Subsequence (LCS) algorithm. The resulting "
     "similarity percentage is compared with a configurable threshold to give a Genuine / Forged decision."),
    ("Image preprocessing",
     "1) Load + validate (format, size)  2) Grayscale  3) Resize to 512x256 keeping aspect ratio  "
     "4) Gaussian blur (5x5) for noise reduction  5) Otsu thresholding to a binary image (ink = 1)  "
     "6) Crop the whitespace around the signature  7) Rescale to a fixed 128x48 binary matrix (lightly dilated "
     "so tiny stroke shifts do not break matching)."),
    ("LCS similarity",
     "A subsequence keeps order but may skip elements. For each row (and each column) of the two binary matrices "
     "the exact LCS length is computed (bit-parallel algorithm, verified against the classic dynamic-programming "
     "version). Similarity = sum of LCS lengths / sum of sequence lengths, averaged over rows and columns. "
     "Because most cells are background, scores are naturally high; choose the threshold with that in mind."),
    ("Threshold",
     "Similarity >= threshold -> Genuine, otherwise Forged. Raising the threshold rejects more forgeries but also "
     "more genuine signatures (see tools/evaluate_synthetic.py); lowering it does the opposite. The default is 88%, picked by experiment on "
     "synthetic samples only - tune it for your own data."),
    ("Limitations",
     "This is an educational prototype, NOT a production-grade biometric authentication system. It uses no "
     "learned model, is sensitive to scale/rotation/stroke thickness, and skilled forgeries can score highly. "
     "Do not use it for security or legal decisions."),
    ("Technologies",
     "Python 3  •  CustomTkinter / Tkinter (GUI)  •  OpenCV (image processing)  •  NumPy  •  Pillow  •  SQLite (history)"),
]


class AboutView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(self, text="Signature Verification System", text_color=T.TEXT,
                     font=(T.SERIF, 24, "bold")).pack(anchor="w", padx=4)
        ctk.CTkLabel(self, text="HANDWRITTEN SIGNATURE AUTHENTICATION  •  v1.0", text_color=T.GOLD,
                     font=(T.FONT_FAMILY, 11)).pack(anchor="w", padx=4, pady=(0, 8))
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        for title, body in SECTIONS:
            card = panel(scroll)
            card.pack(fill="x", pady=4, padx=2)
            heading(card, title, 13, T.GOLD).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(card, text=body, text_color=T.TEXT, justify="left", anchor="w", wraplength=780,
                         font=(T.FONT_FAMILY, 12)).pack(fill="x", padx=14, pady=(0, 12))
