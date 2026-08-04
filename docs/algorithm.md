# Algorithm details

## Preprocessing

- Grayscale conversion simplifies intensity operations.
- Resize to fixed size to standardize matrices.
- Gaussian blur reduces noise before thresholding.
- Otsu thresholding binarizes the image.
- Cropping removes empty borders to reduce matrix size.

## Binary Matrix

- Pixels below intensity 128 are considered ink (`1`), otherwise background (`0`).

## Compression

- Remove all-zero rows and columns to minimize size.
- Optional Run-Length Encoding (RLE) provides compact representation for long runs.

## Sequence conversion

- Flatten the matrix row-wise into a single binary string.

## LCS

- Dynamic programming approach with O(n*m) time and O(n*m) space for strings of lengths n and m.
- `lcs_length()` computes length; `lcs_string()` reconstructs one optimal LCS.

## Similarity

- Similarity = (LCS length / max(len(a), len(b))) * 100
