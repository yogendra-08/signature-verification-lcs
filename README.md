# Signature Verification System

Desktop app (Python / CustomTkinter / OpenCV / NumPy / Pillow) that compares two handwritten signature
images with real image processing and the **Longest Common Subsequence (LCS)** algorithm, then reports a
similarity percentage and a Genuine / Forged decision against a configurable threshold.

> **Educational prototype - not a production-grade biometric authentication system.**
> No learned model; sensitive to scale, rotation, stroke thickness; skilled forgeries can score high.
> Do not use it for security or legal decisions.

## Install & run (Windows / Linux / macOS)
```
python -m venv venv
venv\Scripts\activate          (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
python main.py
```
Python 3.9+ with Tkinter (included in the Windows installer; on Debian/Ubuntu: `sudo apt install python3-tk`).

## Using it
* **Verify** - upload reference + test signature (Upload / Clear per panel), adjust the threshold slider,
  press *Verify Signatures*. *Clear* resets everything, *Save Result* exports a PNG report or JSON.
  Every verification is stored automatically in History.
* **Preprocess** - choose Reference or Test to see the 6 real stages: original, grayscale, resized,
  Gaussian blur, Otsu binary, cropped signature.
* **History** - SQLite records (date, filenames, similarity, decision, threshold); view, delete, clear all.
  Missing image files are handled gracefully. DB: `~/.signature_verification_system/history.db`
  (override with env var `SVS_DB`).
* **About** - method, LCS explanation, limitations.

## How the similarity works
Grayscale -> resize 512x256 (aspect kept) -> Gaussian blur 5x5 -> Otsu threshold -> crop whitespace ->
128x48 binary matrix (3x3 dilation for tolerance). Exact LCS (bit-parallel, tested against classic DP) is
computed for every row and column pair; similarity = sum(LCS) / sum(lengths), row/column average.
Decision: `similarity >= threshold -> Genuine`. Higher threshold = stricter.

## Threshold & measured behaviour (synthetic data only)
`python tools/evaluate_synthetic.py` (40 distorted same-name vs 40 different-name synthetic signatures):
genuine mean 93.2 % (min 83.9), forged mean 82.0 % (max 87.6). Because background cells match easily, scores
are compressed and the classes overlap. Threshold 85 % accepted 98 % genuine / 25 % forged; **88 % (default)**
accepted ~80 % genuine / 0 % forged. These numbers come from synthetic images, not real signatures - tune
the threshold on your own data.

## Tests
```
pytest tests                                  # unit tests (LCS, pipeline, validation, threshold, SQLite)
python tests/gui_e2e.py                       # drives the real GUI + regenerates screenshots/
# headless Linux: xvfb-run -a -s "-screen 0 1600x1000x24" python tests/gui_e2e.py
```

## Layout
`main.py`, `src/gui` (views), `src/image_processing`, `src/algorithms` (LCS + verifier), `src/database`,
`src/utils`, `assets/`, `sample_data/` (**synthetic samples**, see its README), `screenshots/`, `tests/`, `tools/`.
