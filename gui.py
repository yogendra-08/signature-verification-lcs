import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
from preprocessing import load_image, preprocess_image
from utils import ensure_dirs
from main import run_demo


class App:
    def __init__(self, root):
        self.root = root
        root.title('Signature Verifier')
        self.ref_path = None
        self.test_path = None

        self.ref_btn = tk.Button(root, text='Load Reference', command=self.load_ref)
        self.ref_btn.pack()
        self.test_btn = tk.Button(root, text='Load Test', command=self.load_test)
        self.test_btn.pack()
        self.run_btn = tk.Button(root, text='Run', command=self.run)
        self.run_btn.pack()
        self.output = tk.Label(root, text='No result yet')
        self.output.pack()

    def load_ref(self):
        p = filedialog.askopenfilename()
        if p:
            self.ref_path = p

    def load_test(self):
        p = filedialog.askopenfilename()
        if p:
            self.test_path = p

    def run(self):
        if not self.ref_path or not self.test_path:
            self.output.config(text='Select both images')
            return
        run_demo(self.ref_path, self.test_path)
        self.output.config(text='Done. See results folder')


def launch():
    ensure_dirs('.')
    root = tk.Tk()
    app = App(root)
    root.mainloop()


if __name__ == '__main__':
    launch()
