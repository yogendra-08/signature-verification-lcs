from utils import ensure_dirs
from preprocessing import load_image, preprocess_image, save_image
from matrix_converter import image_to_binary_matrix
from compressor import remove_empty_rows_cols
from sequence_converter import matrix_to_binary_string
from similarity import similarity_percentage
from verifier import decide
import os


def run_demo(ref_path: str, test_path: str, out_dir: str = 'results'):
    ensure_dirs('.')
    ref = load_image(ref_path)
    test = load_image(test_path)
    ref_p = preprocess_image(ref)
    test_p = preprocess_image(test)
    save_image(os.path.join(out_dir, 'ref_processed.png'), ref_p)
    save_image(os.path.join(out_dir, 'test_processed.png'), test_p)
    ref_mat = image_to_binary_matrix(ref_p)
    test_mat = image_to_binary_matrix(test_p)
    ref_c = remove_empty_rows_cols(ref_mat)
    test_c = remove_empty_rows_cols(test_mat)
    a = matrix_to_binary_string(ref_c)
    b = matrix_to_binary_string(test_c)
    sim = similarity_percentage(a, b)
    label, ok = decide(sim)
    print(f"Similarity: {sim:.2f}% -> {label}")


if __name__ == '__main__':
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument('reference')
    p.add_argument('test')
    p.add_argument('--out', default='results')
    args = p.parse_args()
    run_demo(args.reference, args.test, args.out)
