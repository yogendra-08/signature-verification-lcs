"""History view: list, inspect and delete stored verification records."""
from __future__ import annotations
import os
import customtkinter as ctk
from ..image_processing.pipeline import load_image, ImageValidationError
from ..utils import theme as T
from .widgets import panel, heading, outline_button, ImageBox

COLS = [("Date / Time", 135), ("Reference", 120), ("Test", 120), ("Similarity", 72), ("Decision", 68), ("Thr.", 45)]


class HistoryView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.selected = None
        self.row_widgets = {}
        ctk.CTkLabel(self, text="Verification History", text_color=T.TEXT,
                     font=(T.SERIF, 24, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=4)
        self.count = ctk.CTkLabel(self, text="", text_color=T.MUTED, font=(T.FONT_FAMILY, 12))
        self.count.grid(row=1, column=0, columnspan=2, sticky="w", padx=4, pady=(0, 8))
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(2, weight=1)

        left = panel(self)
        left.grid(row=2, column=0, sticky="nsew", padx=(0, 6))
        hdr = ctk.CTkFrame(left, fg_color="transparent")
        hdr.pack(fill="x", padx=10, pady=(10, 0))
        for t, w in COLS:
            ctk.CTkLabel(hdr, text=t, width=w, anchor="w", text_color=T.GOLD,
                         font=(T.FONT_FAMILY, 11, "bold")).pack(side="left")
        self.list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        self.list.pack(fill="both", expand=True, padx=6, pady=6)
        btns = ctk.CTkFrame(left, fg_color="transparent")
        btns.pack(pady=(0, 10))
        self.btn_delete = outline_button(btns, "Delete Selected", self.delete_selected, 140, T.RED)
        self.btn_delete.pack(side="left", padx=4)
        self.btn_clear = outline_button(btns, "Clear All", self.clear_all, 100)
        self.btn_clear.pack(side="left", padx=4)

        right = panel(self)
        right.grid(row=2, column=1, sticky="nsew")
        heading(right, "Record Details").pack(anchor="w", padx=14, pady=(10, 4))
        self.detail = ctk.CTkLabel(right, text="Select a record to view it.", text_color=T.MUTED,
                                   justify="left", anchor="w", wraplength=330, font=(T.FONT_FAMILY, 11))
        self.detail.pack(fill="x", padx=14)
        self.ref_box = ImageBox(right, (300, 115), (255, 255, 255), "Reference")
        self.ref_box.pack(padx=14, pady=(10, 4))
        self.test_box = ImageBox(right, (300, 115), (255, 255, 255), "Test")
        self.test_box.pack(padx=14, pady=4)

    def refresh(self):
        for w in self.list.winfo_children():
            w.destroy()
        self.row_widgets.clear()
        recs = self.app.db.list()
        self.count.configure(text=f"{len(recs)} record(s) stored locally ({self.app.db.path})")
        if not recs:
            ctk.CTkLabel(self.list, text="No verifications yet. Run one from the Verify view.",
                         text_color=T.MUTED).pack(pady=30)
        for r in recs:
            row = ctk.CTkFrame(self.list, fg_color=T.CARD, corner_radius=6)
            row.pack(fill="x", pady=2)
            col = T.GREEN if r.decision == "Genuine" else T.RED
            cells = [(r.created_at, 135, T.TEXT), (r.ref_name, 120, T.TEXT), (r.test_name, 120, T.TEXT),
                     (f"{r.similarity:.2f}%", 72, T.TEXT), (r.decision, 68, col), (f"{r.threshold:.0f}%", 45, T.MUTED)]
            for text, w, c in cells:
                lab = ctk.CTkLabel(row, text=text[:19], width=w, anchor="w", text_color=c, font=(T.FONT_FAMILY, 11))
                lab.pack(side="left", padx=(4, 0), pady=5)
                lab.bind("<Button-1>", lambda e, rid=r.id: self.select(rid))
            row.bind("<Button-1>", lambda e, rid=r.id: self.select(rid))
            self.row_widgets[r.id] = row
        if self.selected in self.row_widgets:
            self.select(self.selected)
        else:
            self.selected = None
            self._clear_detail()

    def _clear_detail(self):
        self.detail.configure(text="Select a record to view it.")
        self.ref_box.clear("Reference"); self.test_box.clear("Test")

    def select(self, rec_id):
        self.selected = rec_id
        for rid, row in self.row_widgets.items():
            row.configure(fg_color=T.PURPLE if rid == rec_id else T.CARD)
        r = self.app.db.get(rec_id)
        if not r:
            return
        self.detail.configure(text=(f"Date: {r.created_at}\nReference: {r.ref_path}\nTest: {r.test_path}\n"
                                    f"Similarity: {r.similarity:.2f}%   Threshold: {r.threshold:.0f}%\n"
                                    f"Decision: {r.decision}"), text_color=T.TEXT)
        for box, path in ((self.ref_box, r.ref_path), (self.test_box, r.test_path)):
            try:
                box.show(load_image(path))
            except ImageValidationError:
                box.clear("Image file missing or unreadable:\n" + os.path.basename(path))

    def delete_selected(self):
        if self.selected is None:
            self.app.set_status("Select a record first.", error=True)
            return
        if self.app.confirm("Delete record", "Delete the selected history record?"):
            self.app.db.delete(self.selected)
            self.selected = None
            self.refresh()
            self.app.set_status("Record deleted.")

    def clear_all(self):
        if self.app.confirm("Clear history", "Delete ALL history records?"):
            n = self.app.db.clear()
            self.selected = None
            self.refresh()
            self.app.set_status(f"Cleared {n} record(s).")
