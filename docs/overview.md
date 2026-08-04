# Overview

This document explains the architecture and flow of the Signature Verification project.

Pipeline:

1. Image preprocessing (see `preprocessing.py`)
2. Binary matrix conversion (see `matrix_converter.py`)
3. Matrix compression and optional RLE (see `compressor.py`)
4. Sequence conversion (see `sequence_converter.py`)
5. LCS comparison and similarity (see `lcs.py` and `similarity.py`)
6. Decision and reporting (see `verifier.py` and `main.py`)
