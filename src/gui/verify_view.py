"""Verify dashboard: reference / test / result panels."""
from __future__ import annotations
import os, threading
from tkinter import filedialog
import customtkinter as ctk
from ..algorithms.verifier import verify, decide, DEFAULT_THRESHOLD
from ..image_processing.pipeline import load_image, preprocess, ImageValidationError, SUPPORTED_EXT
from ..utils import theme as T
from ..utils.report import save_report
from .widgets import panel, heading, primary_button, outline_button, ImageBox, Gauge

STEPS = ["Grayscale Conversion", "Resize & Denoise (Blur)", "Threshold (Binary)", "LCS Similarity Calculation"]


class VerifyView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.model = app.model
        self._worker = None
        self._pending = None
        self.threshold = DEFAULT_THRESHOLD

        ctk.CTkLabel(self, text="Signature Verification System", text_color=T.TEXT,
                     font=(T.SERIF, 24, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", padx=4)
        ctk.CTkLabel(self, text="Verify handwritten signatures using image processing and LCS similarity.",
                     text_color=T.MUTED, font=(T.FONT_FAMILY, 12)).grid(row=1, column=0, columnspan=3,
                                                                       sticky="w", padx=4, pady=(0, 10))
        for c in range(3):
            self.grid_columnconfigure(c, weight=1, uniform="col")
        self.grid_rowconfigure(2, weight=1, uniform="r")
        self.grid_rowconfigure(3, weight=1, uniform="r")

        self.ref_card, self.ref_box, self.ref_name = self._sig_card(0, "Reference Signature", "ref")
        self.test_card, self.test_box, self.test_name = self._sig_card(1, "Test Signature", "test")
        self._binary_cards()
        self._result_panel()
        self._action_bar()
        self._refresh_buttons()

    # ---------- layout ----------
    def _sig_card(self, col, title, which):
        card = panel(self)
        card.grid(row=2, column=col, sticky="nsew", padx=5, pady=5)
        heading(card, title).pack(anchor="w", padx=14, pady=(10, 6))
        box = ImageBox(card, (250, 125), (255, 255, 255), "No signature loaded")
        box.pack(padx=14)
        name = ctk.CTkLabel(card, text="-", text_color=T.MUTED, font=(T.FONT_FAMILY, 11), anchor="w")
        name.pack(fill="x", padx=14, pady=(4, 2))
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(pady=(2, 12))
        up = outline_button(row, "Upload", lambda: self.choose(which), width=95)
        up.pack(side="left", padx=3)
        cl = outline_button(row, "Clear", lambda: self.clear_one(which), width=80)
        cl.pack(side="left", padx=3)
        setattr(self, f"{which}_upload", up)
        return card, box, name

    def _binary_cards(self):
        self.bin_ref_card = panel(self)
        self.bin_ref_card.grid(row=3, column=0, sticky="nsew", padx=5, pady=5)
        self.bin_test_card = panel(self)
        self.bin_test_card.grid(row=3, column=1, sticky="nsew", padx=5, pady=5)
        for card, t in ((self.bin_ref_card, "Preprocessing (Binary) - Reference"),
                        (self.bin_test_card, "Preprocessing (Binary) - Test")):
            heading(card, t).pack(anchor="w", padx=14, pady=(10, 6))
        self.bin_ref = ImageBox(self.bin_ref_card, (250, 110), (0, 0, 0), "Binary appears after loading")
        self.bin_ref.pack(padx=14, pady=(0, 12))
        self.bin_test = ImageBox(self.bin_test_card, (250, 110), (0, 0, 0), "Binary appears after loading")
        self.bin_test.pack(padx=14, pady=(0, 12))

    def _result_panel(self):
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=2, column=2, rowspan=2, sticky="nsew", padx=5, pady=5)
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)
        res = panel(right)
        res.grid(row=0, column=0, sticky="nsew")
        heading(res, "Result").pack(anchor="w", padx=14, pady=(10, 4))
        self.res_box = ctk.CTkFrame(res, fg_color=T.GREY_BG, border_width=1, border_color=T.GOLD_DIM,
                                    corner_radius=8)
        self.res_box.pack(fill="x", padx=14)
        self.res_icon = ctk.CTkLabel(self.res_box, text="?", width=44, height=44, corner_radius=8,
                                     fg_color="#2A2A33", text_color=T.MUTED, font=(T.FONT_FAMILY, 24, "bold"))
        self.res_icon.pack(pady=(12, 4))
        self.res_title = ctk.CTkLabel(self.res_box, text="Awaiting images", text_color=T.MUTED,
                                      font=(T.FONT_FAMILY, 19, "bold"))
        self.res_title.pack()
        self.res_sim = ctk.CTkLabel(self.res_box, text="Similarity (LCS): -", text_color=T.TEXT,
                                    font=(T.FONT_FAMILY, 13))
        self.res_sim.pack(pady=(0, 12))
        self.gauge = Gauge(res)
        self.gauge.pack(fill="x", padx=14, pady=(8, 0))
        self.res_info = ctk.CTkLabel(res, text="Load both signatures, then press Verify.", text_color=T.MUTED,
                                     font=(T.FONT_FAMILY, 11), justify="left", anchor="w", wraplength=260)
        self.res_info.pack(fill="x", padx=14, pady=(4, 6))
        # threshold control
        heading(res, "Decision threshold", 12, T.GOLD).pack(anchor="w", padx=14)
        self.thr_label = ctk.CTkLabel(res, text="", text_color=T.TEXT, font=(T.FONT_FAMILY, 12))
        self.thr_label.pack(anchor="w", padx=14)
        self.thr_slider = ctk.CTkSlider(res, from_=50, to=99, number_of_steps=49, command=self._on_threshold,
                                        button_color=T.GOLD, progress_color=T.PURPLE, button_hover_color=T.GOLD)
        self.thr_slider.set(self.threshold)
        self.thr_slider.pack(fill="x", padx=14, pady=(2, 2))
        ctk.CTkLabel(res, text=("Higher = stricter: fewer forgeries accepted, but more genuine signatures "
                                "rejected. Lower = more lenient."), text_color=T.MUTED, wraplength=260,
                     justify="left", anchor="w", font=(T.FONT_FAMILY, 10)).pack(fill="x", padx=14, pady=(0, 10))
        self._on_threshold(self.threshold)

        steps = panel(right)
        steps.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        heading(steps, "Process Steps").pack(anchor="w", padx=14, pady=(10, 4))
        self.step_labels = []
        for s in STEPS:
            lab = ctk.CTkLabel(steps, text="•  " + s, text_color=T.MUTED, anchor="w", font=(T.FONT_FAMILY, 11))
            lab.pack(fill="x", padx=16, pady=1)
            self.step_labels.append((lab, s))
        ctk.CTkLabel(steps, text="Educational prototype - not a production-grade biometric system.",
                     text_color=T.GOLD_DIM, wraplength=260, justify="left", anchor="w",
                     font=(T.FONT_FAMILY, 10, "italic")).pack(fill="x", padx=14, pady=(8, 10))

    def _action_bar(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=4, column=0, columnspan=3, pady=(8, 0))
        self.btn_verify = primary_button(bar, "▶  Verify Signatures", self.start_verify, 180)
        self.btn_verify.pack(side="left", padx=6)
        self.btn_clear = outline_button(bar, "⟳  Clear", self.clear_all, 120)
        self.btn_clear.pack(side="left", padx=6)
        self.btn_save = outline_button(bar, "Save Result", self.save_result, 130, T.GOLD)
        self.btn_save.pack(side="left", padx=6)
        self.progress = ctk.CTkProgressBar(bar, mode="indeterminate", width=140, progress_color=T.PURPLE)

    # ---------- loading ----------
    def choose(self, which):
        path = filedialog.askopenfilename(
            title=f"Select {'reference' if which == 'ref' else 'test'} signature",
            filetypes=[("Images", " ".join("*" + e for e in SUPPORTED_EXT)), ("All files", "*.*")])
        if path:
            self.load(which, path)

    def load(self, which, path) -> bool:
        try:
            img = load_image(path)
            stages = preprocess(img)
        except ImageValidationError as exc:
            self.app.show_error("Invalid image", f"{os.path.basename(path)}:\n{exc}")
            self.app.set_status(f"Could not load image: {exc}", error=True)
            return False
        setattr(self.model, f"{which}_path", path)
        setattr(self.model, f"{which}_stages", stages)
        box, name, bbox = ((self.ref_box, self.ref_name, self.bin_ref) if which == "ref"
                           else (self.test_box, self.test_name, self.bin_test))
        box.show(stages.original)
        name.configure(text=os.path.basename(path))
        bbox.show(stages.binary, (0, 0, 0))
        self._reset_result()
        self._refresh_buttons()
        self.app.set_status(f"Loaded {'reference' if which == 'ref' else 'test'} signature: "
                            f"{os.path.basename(path)}")
        return True

    def load_reference(self, path): return self.load("ref", path)
    def load_test(self, path): return self.load("test", path)

    def clear_one(self, which):
        setattr(self.model, f"{which}_path", None)
        setattr(self.model, f"{which}_stages", None)
        box, name, bbox = ((self.ref_box, self.ref_name, self.bin_ref) if which == "ref"
                           else (self.test_box, self.test_name, self.bin_test))
        box.clear(); bbox.clear(); name.configure(text="-")
        self._reset_result()
        self._refresh_buttons()
        self.app.set_status("Signature cleared.")

    def clear_all(self):
        if self._worker and self._worker.is_alive():
            return
        self.clear_one("ref"); self.clear_one("test")
        self.app.set_status("Interface reset.")

    # ---------- verification ----------
    def _refresh_buttons(self):
        ready = self.model.ref_stages is not None and self.model.test_stages is not None
        busy = bool(self._worker and self._worker.is_alive())
        self.btn_verify.configure(state="normal" if ready and not busy else "disabled")
        self.btn_save.configure(state="normal" if self.model.result is not None else "disabled")

    def start_verify(self):
        if self.model.ref_stages is None or self.model.test_stages is None:
            return
        ref_m, test_m, thr = self.model.ref_stages.matrix, self.model.test_stages.matrix, self.threshold
        self._pending = None
        self.btn_verify.configure(state="disabled", text="Processing…")
        self.progress.pack(side="left", padx=10)
        self.progress.start()
        self.app.set_status("Comparing signatures with LCS…")
        for lab, s in self.step_labels:
            lab.configure(text="✓  " + s if s != STEPS[3] else "•  " + s, text_color=T.TEXT if s != STEPS[3] else T.MUTED)

        def work():
            try:
                self._pending = ("ok", verify(ref_m, test_m, thr))
            except Exception as exc:  # reported in the UI thread
                self._pending = ("err", exc)
        self._worker = threading.Thread(target=work, daemon=True)
        self._worker.start()
        self.after(40, self._poll)

    def _poll(self):
        if self._worker.is_alive() or self._pending is None:
            self.after(40, self._poll)
            return
        self.progress.stop(); self.progress.pack_forget()
        self.btn_verify.configure(text="▶  Verify Signatures")
        kind, payload = self._pending
        if kind == "err":
            self.app.show_error("Verification failed", str(payload))
            self.app.set_status(f"Verification failed: {payload}", error=True)
        else:
            self.model.result = payload
            self.model.result_refs = (self.model.ref_path, self.model.test_path)
            self._show_result(payload)
            try:
                self.app.db.add(self.model.ref_path, self.model.test_path, payload.similarity_pct,
                                payload.decision, payload.threshold_pct)
            except Exception as exc:
                self.app.set_status(f"Result shown, but history could not be saved: {exc}", error=True)
            else:
                self.app.set_status(f"{payload.decision}: similarity {payload.similarity_pct:.2f}% "
                                    f"(threshold {payload.threshold_pct:.0f}%). Saved to history.")
        self._refresh_buttons()

    def _show_result(self, r):
        ok = r.decision == "Genuine"
        self.res_box.configure(fg_color=T.GREEN_BG if ok else T.RED_BG, border_color=T.GREEN if ok else T.RED)
        self.res_icon.configure(text="✓" if ok else "✕", fg_color=T.GREEN if ok else T.RED, text_color="white")
        self.res_title.configure(text=r.decision, text_color=T.GREEN if ok else T.RED)
        self.res_sim.configure(text=f"Similarity (LCS): {r.similarity_pct:.2f}%")
        self.gauge.set(r.similarity_pct, r.threshold_pct)
        self.res_info.configure(
            text=(f"Threshold used: {r.threshold_pct:.0f}%  •  LCS matched {r.lcs_total:,} of "
                  f"{r.length_total:,} matrix cells  •  {r.elapsed_ms:.0f} ms"),
            text_color=T.TEXT)
        for lab, s in self.step_labels:
            lab.configure(text="✓  " + s, text_color=T.TEXT)

    def _reset_result(self):
        self.model.result = None
        self.res_box.configure(fg_color=T.GREY_BG, border_color=T.GOLD_DIM)
        self.res_icon.configure(text="?", fg_color="#2A2A33", text_color=T.MUTED)
        self.res_title.configure(text="Awaiting images" if not self._both() else "Ready to verify",
                                 text_color=T.MUTED)
        self.res_sim.configure(text="Similarity (LCS): -")
        self.gauge.set(None, self.threshold)
        self.res_info.configure(text="Load both signatures, then press Verify." if not self._both()
                                else "Press Verify Signatures to compare.", text_color=T.MUTED)
        for lab, s in self.step_labels:
            lab.configure(text="•  " + s, text_color=T.MUTED)

    def _both(self):
        return self.model.ref_stages is not None and self.model.test_stages is not None

    # ---------- threshold ----------
    def _on_threshold(self, value):
        self.threshold = float(round(value))
        self.thr_label.configure(text=f"{self.threshold:.0f}%  (similarity ≥ threshold → Genuine)")
        r = self.model.result
        if r is not None:                       # re-apply decision to the already computed similarity
            r.threshold_pct = self.threshold
            r.decision = decide(r.similarity_pct, self.threshold)
            self._show_result(r)
        else:
            self.gauge.set(None, self.threshold)

    def set_threshold(self, value):
        self.thr_slider.set(value)
        self._on_threshold(value)

    # ---------- save ----------
    def save_result(self):
        r = self.model.result
        if r is None:
            return
        path = filedialog.asksaveasfilename(
            title="Save verification result", defaultextension=".png",
            filetypes=[("PNG report", "*.png"), ("JSON data", "*.json")])
        if path:
            self.save_to(path)

    def save_to(self, path):
        r = self.model.result
        try:
            out = save_report(path, os.path.basename(self.model.ref_path), os.path.basename(self.model.test_path),
                              self.model.ref_stages, self.model.test_stages, r)
        except Exception as exc:
            self.app.show_error("Save failed", str(exc))
            return None
        self.app.set_status(f"Result saved to {out}")
        return out
