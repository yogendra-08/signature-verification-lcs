import os, random, sqlite3, sys
import numpy as np
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.algorithms.lcs import lcs_length_dp, lcs_length_bitparallel, lcs_similarity
from src.algorithms.verifier import verify, decide
from src.database.history import HistoryDB
from src.image_processing.pipeline import load_image, preprocess, ImageValidationError

SD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sample_data")
S = lambda n: os.path.join(SD, n)


def test_lcs_known_values():
    assert lcs_length_dp("ABCBDAB", "BDCABA") == 4
    assert lcs_length_bitparallel([0, 1, 1, 0], [1, 0, 1, 0]) == lcs_length_dp([0, 1, 1, 0], [1, 0, 1, 0])
    assert lcs_length_bitparallel([], [1]) == 0


def test_bitparallel_matches_dp_random():
    rnd = random.Random(0)
    for _ in range(300):
        a = [rnd.randint(0, 1) for _ in range(rnd.randint(0, 40))]
        b = [rnd.randint(0, 1) for _ in range(rnd.randint(0, 40))]
        assert lcs_length_bitparallel(a, b) == lcs_length_dp(a, b)


def test_similarity_identical_and_errors():
    m = (np.random.default_rng(1).random((10, 20)) > .5).astype(np.uint8)
    assert lcs_similarity(m, m).percent == 100.0
    with pytest.raises(ValueError):
        lcs_similarity(m, m[:5])
    with pytest.raises(ValueError):
        lcs_similarity(np.zeros((0, 0)), np.zeros((0, 0)))


def test_pipeline_stages():
    st = preprocess(load_image(S("SAMPLE_reference_YBhange.png")))
    assert st.matrix.shape == (48, 128) and set(np.unique(st.matrix)) <= {0, 1}
    assert st.cropped.shape[0] <= st.binary.shape[0]


def test_invalid_images(tmp_path):
    with pytest.raises(ImageValidationError):
        load_image(str(tmp_path / "missing.png"))
    bad = tmp_path / "bad.png"; bad.write_bytes(b"not an image")
    with pytest.raises(ImageValidationError):
        load_image(str(bad))
    txt = tmp_path / "a.txt"; txt.write_text("x")
    with pytest.raises(ImageValidationError):
        load_image(str(txt))
    with pytest.raises(ImageValidationError):
        preprocess(load_image(S("SAMPLE_invalid_blank.png")))


def test_threshold_controls_decision():
    ref = preprocess(load_image(S("SAMPLE_reference_YBhange.png"))).matrix
    tst = preprocess(load_image(S("SAMPLE_test_genuine_YBhange_1.png"))).matrix
    pct = verify(ref, tst, 50).similarity_pct
    assert verify(ref, tst, pct).decision == "Genuine"          # >= threshold
    assert verify(ref, tst, min(pct + 0.5, 100)).decision == "Forged"
    assert decide(80, 80) == "Genuine" and decide(79.99, 80) == "Forged"
    with pytest.raises(ValueError):
        verify(ref, tst, 150)


def test_genuine_scores_higher_than_forged_on_samples():
    ref = preprocess(load_image(S("SAMPLE_reference_YBhange.png"))).matrix
    g = verify(ref, preprocess(load_image(S("SAMPLE_test_genuine_YBhange_1.png"))).matrix).similarity_pct
    f = verify(ref, preprocess(load_image(S("SAMPLE_test_forged_AKumar.png"))).matrix).similarity_pct
    assert g > f


def test_history_db(tmp_path):
    db = HistoryDB(str(tmp_path / "h.db"))
    i = db.add("/a/ref.png", "/a/test.png", 91.5, "Genuine", 85)
    db.add("/a/r2.png", "/a/t2.png", 70.0, "Forged", 85)
    assert len(db.list()) == 2 and db.get(i).decision == "Genuine"
    assert db.delete(i) and not db.delete(i) and len(db.list()) == 1
    assert db.clear() == 1 and db.list() == []
