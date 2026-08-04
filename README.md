# Signature Verification using Image Processing and Longest Common Subsequence (LCS)

Project scaffold for verifying handwritten signatures by converting images to binary matrices, compressing them, converting to binary strings, and comparing via LCS.

See [plan.txt](plan.txt) for full project specification.

## Quick start

Install dependencies:

```bash
pip install -r requirements.txt
```

Run a quick demo:

```bash
python main.py dataset/reference/sample1.png dataset/test/sample1.png
```

## Project Overview

This project verifies whether two handwritten signatures likely belong to the same person. The pipeline:

- Preprocess images (grayscale, resize, blur, threshold, crop)
- Convert to binary matrix (0 for background, 1 for ink)
- Compress matrices by removing empty rows/columns (optional RLE)
- Convert matrices to binary strings
- Compute Longest Common Subsequence (LCS) between strings
- Compute similarity percentage and decide Genuine/Forged

## Folder structure

- `dataset/` — contains `reference/` and `test/` sample signatures
- `results/` — processed outputs and reports
- `docs/` — design docs and algorithm explanations

## Files of interest

- `config.py`: runtime settings and thresholds
- `preprocessing.py`: image cleaning and normalization
- `matrix_converter.py`: image -> binary matrix
- `compressor.py`: compression helpers (empty-row/col removal, RLE)
- `sequence_converter.py`: flatten/encode matrices
- `lcs.py`: LCS implementation (length, string, DP table)
- `similarity.py`: compute similarity percentage
- `verifier.py`: decision logic vs threshold
- `gui.py`: simple Tkinter GUI
- `main.py`: CLI runner for quick demos

## Installation

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows
pip install -r requirements.txt
```

## How to run

CLI demo:

```bash
python main.py dataset/reference/sample1.png dataset/test/sample1.png
```

GUI:

```bash
python gui.py
```

## Testing

Run unit tests with `pytest`:

```bash
pytest -q
```

## Future work

- Add more robust preprocessing options (adaptive thresholding)
- Improve feature extraction beyond raster LCS (structural features)
- Add dataset and benchmarking scripts
- Add more unit tests and CI


