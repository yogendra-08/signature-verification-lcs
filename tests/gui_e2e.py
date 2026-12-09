"""End-to-end GUI test: drives the REAL application and captures screenshots.

Run:  xvfb-run -a -s "-screen 0 1600x1000x24" python tests/gui_e2e.py   (Linux)
On Windows just run it normally (screenshots use PIL.ImageGrab).
"""
import os, sys, tempfile, time, subprocess, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from PIL import ImageGrab
from src.gui.app import App
from src.algorithms.verifier import verify
from src.image_processing.pipeline import load_image, preprocess

SD, SHOTS = os.path.join(ROOT, "sample_data"), os.path.join(ROOT, "screenshots")
os.makedirs(SHOTS, exist_ok=True)
tmp = tempfile.mkdtemp()
app = App(db_path=os.path.join(tmp, "e2e.db"))
errors, confirms = [], []
app.show_error = lambda t, m: errors.append((t, m))
app.confirm = lambda t, m: (confirms.append(t), True)[1]
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)


def pump(sec=0.3):
    end = time.time() + sec
    while time.time() < end:
        app.update(); time.sleep(0.02)


def shot(name):
    pump(0.5)
    x, y, w, h = app.winfo_rootx(), app.winfo_rooty(), app.winfo_width(), app.winfo_height()
    if sys.platform.startswith("linux"):
        subprocess.run(["import", "-window", "root", "-crop", f"{w}x{h}+{x}+{y}", "+repage",
                        os.path.join(SHOTS, name)], check=True)
    else:
        ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(os.path.join(SHOTS, name))


def run_verify():
    app.verify_view.btn_verify.invoke()
    t0 = time.time()
    while app.model.result is None and time.time() - t0 < 15:
        pump(0.05)
    pump(0.2)


S = lambda n: os.path.join(SD, n)
v = app.verify_view
pump(0.5)
check("application launches without errors", app.winfo_exists())
check("Verify disabled before images loaded", str(v.btn_verify.cget("state")) == "disabled")
shot("01-main-dashboard.png")

check("reference image loads", v.load_reference(S("SAMPLE_reference_YBhange.png")))
check("Verify still disabled with only one image", str(v.btn_verify.cget("state")) == "disabled")
check("test image loads", v.load_test(S("SAMPLE_test_genuine_YBhange_1.png")))
check("Verify enabled with both images", str(v.btn_verify.cget("state")) == "normal")
shot("02-signature-uploaded.png")

# invalid inputs
bad = os.path.join(tmp, "broken.png"); open(bad, "wb").write(b"garbage")
txt = os.path.join(tmp, "notes.txt"); open(txt, "w").write("hi")
before = len(errors)
check("corrupt image rejected", not v.load_test(bad))
check("wrong file type rejected", not v.load_test(txt))
check("blank image rejected", not v.load_test(S("SAMPLE_invalid_blank.png")))
check("missing file rejected", not v.load_test(os.path.join(tmp, "nope.png")))
check("4 error dialogs raised, previous test image kept",
      len(errors) - before == 4 and app.model.test_path == S("SAMPLE_test_genuine_YBhange_1.png"))

# verification
run_verify()
r = app.model.result
exp = verify(preprocess(load_image(S("SAMPLE_reference_YBhange.png"))).matrix,
             preprocess(load_image(S("SAMPLE_test_genuine_YBhange_1.png"))).matrix, v.threshold)
check("verification produces calculated similarity matching direct computation",
      r is not None and r.similarity_pct == exp.similarity_pct)
print("   similarity =", r.similarity_pct, "threshold =", r.threshold_pct, "decision =", r.decision)
check("decision follows threshold (>= -> Genuine)", r.decision == ("Genuine" if r.similarity_pct >= r.threshold_pct else "Forged"))
check("result label shown in UI", r.decision in v.res_title.cget("text") and f"{r.similarity_pct:.2f}%" in v.res_sim.cget("text"))
shot("03-verification-result.png")

v.set_threshold(min(99, int(r.similarity_pct) + 1))
check("raising threshold above similarity flips decision to Forged", app.model.result.decision == "Forged" and v.res_title.cget("text") == "Forged")
v.set_threshold(50)
check("lowering threshold flips decision to Genuine", app.model.result.decision == "Genuine")
v.set_threshold(88)

# save result
out_png = v.save_to(os.path.join(tmp, "result.png")); out_json = v.save_to(os.path.join(tmp, "result.json"))
check("Save Result writes PNG and JSON", os.path.getsize(out_png) > 1000 and json.load(open(out_json))["decision"] in ("Genuine", "Forged"))

# forged pair + more history
v.load_test(S("SAMPLE_test_forged_SPatil.png")); run_verify()
f = app.model.result
check("different-name sample scores lower than same-name sample", f.similarity_pct < r.similarity_pct)
print("   forged-sample similarity =", f.similarity_pct, f.decision)
v.load_test(S("SAMPLE_test_genuine_YBhange_2.png")); run_verify()

# preprocessing view
app.nav_buttons["Preprocess"].invoke(); pump(0.5)
pv = app.views["Preprocess"]
check("preprocess view shows all 6 stages for reference", all(b._img is not None for b, _ in pv.boxes.values()) and len(pv.boxes) == 6)
pv.selector.set("Test"); pv.refresh(); pump(0.3)
check("preprocess view shows stages for test selection", all(b._img is not None for b, _ in pv.boxes.values()))
pv.selector.set("Reference"); pv.refresh()
shot("04-preprocessing.png")

# history
app.nav_buttons["History"].invoke(); pump(0.5)
hv = app.views["History"]
n = len(app.db.list())
check("history records saved and listed (3 verifications)", n == 3 and len(hv.row_widgets) == 3)
rec = app.db.list()[0]
check("record has date, filenames, similarity, decision, threshold",
      all([rec.created_at, rec.ref_name, rec.test_name, rec.similarity, rec.decision, rec.threshold]))
hv.select(rec.id); pump(0.3)
shot("05-history.png")
# missing file handled
mid = app.db.add(os.path.join(tmp, "gone_ref.png"), os.path.join(tmp, "gone_test.png"), 50.0, "Forged", 88)
hv.refresh(); hv.select(mid); pump(0.2)
check("missing image files handled gracefully", "missing" in hv.ref_box.cget("text").lower())
hv.selected = mid; hv.delete_selected(); pump(0.2)
check("delete selected record works (missing-file record)", app.db.get(mid) is None and confirms)
hv.select(rec.id); hv.delete_selected()
check("delete selected record works", app.db.get(rec.id) is None and len(app.db.list()) == 2)
hv.clear_all()
check("clear all history works", app.db.list() == [] and len(hv.row_widgets) == 0)

# about
app.nav_buttons["About"].invoke(); pump(0.5)
shot("06-about.png")
check("About view opens", app.current == "About")

# clear
app.nav_buttons["Verify"].invoke(); pump(0.3)
v.btn_clear.invoke(); pump(0.3)
check("Clear resets interface", app.model.ref_stages is None and app.model.test_stages is None and app.model.result is None
      and str(v.btn_verify.cget("state")) == "disabled" and v.ref_name.cget("text") == "-" and v.res_title.cget("text") == "Awaiting images")

app.destroy()
failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
