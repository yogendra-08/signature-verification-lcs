"""Main window, sidebar navigation and shared state."""
from __future__ import annotations
from dataclasses import dataclass
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image
from ..database.history import HistoryDB
from ..utils import theme as T
from ..utils.helpers import asset_path, default_db_path
from .verify_view import VerifyView
from .preprocess_view import PreprocessView
from .history_view import HistoryView
from .about_view import AboutView


@dataclass
class AppState:
    ref_path: str = None
    test_path: str = None
    ref_stages: object = None
    test_stages: object = None
    result: object = None
    result_refs: tuple = None


class App(ctk.CTk):
    NAV = [("Verify", "⌂"), ("Preprocess", "▣"), ("History", "◷"), ("About", "ⓘ")]

    def __init__(self, db_path: str = None):
        ctk.set_appearance_mode("dark")
        super().__init__(fg_color=T.BG)
        self.title("Signature Verification")
        self.geometry("1280x800")
        self.minsize(1120, 740)
        self.model = AppState()
        self.db = HistoryDB(db_path or default_db_path())

        side = ctk.CTkFrame(self, width=190, fg_color=T.SIDEBAR, corner_radius=0)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        try:
            logo = ctk.CTkImage(Image.open(asset_path("logo.png")), size=(64, 64))
            ctk.CTkLabel(side, image=logo, text="").pack(pady=(24, 4))
        except Exception:
            pass
        ctk.CTkLabel(side, text="Signature\nVerification", text_color=T.GOLD,
                     font=(T.SERIF, 14, "bold")).pack(pady=(0, 22))
        self.nav_buttons = {}
        for name, icon in self.NAV:
            b = ctk.CTkButton(side, text=f"  {icon}   {name}", anchor="w", height=40, corner_radius=6,
                              fg_color="transparent", hover_color=T.CARD, text_color=T.TEXT,
                              font=(T.FONT_FAMILY, 13), command=lambda n=name: self.show(n))
            b.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[name] = b

        main = ctk.CTkFrame(self, fg_color=T.BG, corner_radius=0)
        main.pack(side="left", fill="both", expand=True)
        self.status = ctk.CTkLabel(main, text="Ready.", anchor="w", text_color=T.MUTED, font=(T.FONT_FAMILY, 11))
        self.status.pack(side="bottom", fill="x", padx=18, pady=(0, 8))
        border = ctk.CTkFrame(main, fg_color=T.BG, border_width=1, border_color=T.GOLD_DIM, corner_radius=14)
        border.pack(fill="both", expand=True, padx=16, pady=(16, 6))
        self.container = ctk.CTkFrame(border, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=16, pady=14)

        self.views = {"Verify": VerifyView(self.container, self), "Preprocess": PreprocessView(self.container, self),
                      "History": HistoryView(self.container, self), "About": AboutView(self.container, self)}
        self.verify_view = self.views["Verify"]
        self.current = None
        self.show("Verify")

    def show(self, name: str):
        if self.current:
            self.views[self.current].pack_forget()
        self.views[name].pack(fill="both", expand=True)
        self.current = name
        for n, b in self.nav_buttons.items():
            b.configure(fg_color=T.PURPLE if n == name else "transparent")
        if name in ("Preprocess", "History"):
            self.views[name].refresh()

    def set_status(self, text: str, error: bool = False):
        self.status.configure(text=text, text_color=T.RED if error else T.MUTED)

    # Dialog wrappers (kept separate so tests can replace them)
    def show_error(self, title, msg):
        messagebox.showerror(title, msg, parent=self)

    def confirm(self, title, msg) -> bool:
        return messagebox.askyesno(title, msg, parent=self)
