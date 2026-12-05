"""Build story/Floxland_Track1.pptx from the real results. Run: python story/make_pptx.py
Numbers are read from results/*.csv so the deck always matches the data."""
import pathlib, pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

ROOT = pathlib.Path(__file__).resolve().parent.parent
real = pd.read_csv(ROOT / "results" / "real.csv"); syn = pd.read_csv(ROOT / "results" / "synthetic.csv")
g = syn.pivot_table(index="lighting", columns="weather", values="detect_rate", aggfunc="mean")
pct = lambda v: f"{v:.0%}"
REAL = pct(real.detect_rate.mean()); REALN = f"{int(real.detect_rate.sum())}/{len(real)}"
NR, DC = pct(g.loc["night", "rain"]), pct(g.loc["day", "clear"])

BG, FG, ACC, RED = RGBColor(0x0E, 0x1A, 0x14), RGBColor(0xF0, 0xF4, 0xF0), RGBColor(0x78, 0xC8, 0x96), RGBColor(0xE6, 0x5A, 0x50)
prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

def slide():
    s = prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb = BG; return s

def text(s, x, y, w, h, lines, size=24, color=FG, bold=False):
    tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame; tf.word_wrap = True
    for i, ln in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if isinstance(ln, tuple): ln, c, sz, b = ln
        else: c, sz, b = color, size, bold
        r = p.add_run(); r.text = ln; r.font.size = Pt(sz); r.font.bold = b; r.font.color.rgb = c; r.font.name = "Calibri"; p.space_after = Pt(10)

def title(s, t, sub=None):
    text(s, 0.6, 0.35, 12, 1, t, 40, FG, True)
    if sub: text(s, 0.6, 1.2, 12, 0.6, sub, 22, ACC)

# 1 Title
s = slide(); text(s, 0.8, 2.0, 11.5, 1.5, "Floxland Stress Test", 60, FG, True)
text(s, 0.8, 3.4, 11.5, 1, "Where do wildlife detectors fail? We simulate the rare conditions they never saw, and measure when they break.", 26, ACC)
text(s, 0.8, 5.6, 11.5, 1, ["Track 1: Flox, Alternative B", "TEAM NAME HERE"], 20, FG)
# 2 Problem
s = slide(); title(s, "The problem")
text(s, 0.6, 1.6, 12, 5, [
 "Animals on roads, rails and airport fences endanger people and wildlife.",
 "Detection models need footage of rare conditions (night, rain, fog) that barely exists: a lynx crossing a road at night in the rain is almost impossible to collect on demand.",
 "So nobody knows where a detector fails until it matters.",
 ("Why it is hard: real rare events cannot be scheduled, and a detector that scores well in daylight can still fail where it is needed most.", ACC, 22, False)], 26)
# 3 Solution
s = slide(); title(s, "The solution: a detector stress test")
text(s, 0.6, 1.4, 6.3, 5.6, [
 "1. 40 real CC-licensed photos of wild cats of genus Lynx (bobcat, Canada, Eurasian, Iberian lynx), from iNaturalist.",
 "2. OpenCV simulates 3 lighting x 3 weather conditions: 360 test images.",
 "3. YOLOv8m detects animals; we measure detection rate per condition.",
 "AI's role: Claude wrote and ran the whole pipeline; YOLOv8 is the detector.",
 (f"Real photos: {REAL} detected ({REALN})   |   Clear day: {DC}   |   Night + rain: {NR}", ACC, 22, True),
 ("Limits: conditions are SIMULATED on real photos (not real weather or generated video); iNaturalist photos are not camera-trap images; COCO YOLO has no lynx class, so any animal class counts; small sample.", RED, 16, False)], 20)
s.shapes.add_picture(str(ROOT / "results" / "detection_heatmap.png"), Inches(7.2), Inches(1.7), width=Inches(5.6))
# 4 Demo
s = slide(); title(s, "Demo")
s.shapes.add_movie(str(ROOT / "demo" / "floxland_live_demo.mp4"), Inches(1.9), Inches(1.4), Inches(9.5), Inches(5.34),
                   poster_frame_image=str(ROOT / "demo" / "tmp" / "f36.png"), mime_type="video/mp4")
text(s, 0.6, 6.85, 12, 0.5, "Code and prototype: https://github.com/SelsabeelA/Hackathon   |   VIDEO LINK (Drive): PASTE HERE", 16, ACC)
# 5 Impact
s = slide(); title(s, "Impact and next steps")
text(s, 0.6, 1.6, 12, 5.3, [
 f"Teams can stress-test a detector before deploying it near roads and rails. Here, detection falls to {NR} at night in the rain.",
 "Flox can use the blind spots found to request targeted data for exactly the failing conditions.",
 "Next: real rain and fog footage, generated video (Wan2.1) for motion and warning time, a wildlife-specific detector such as MegaDetector, and fine-tuning on the failure cases.",
 ("Feasible today: runs on a laptop CPU in minutes. Honest note: simulated conditions and a small sample, so results are indicative only.", ACC, 22, False)], 26)
# 6 Team
s = slide(); title(s, "Team")
text(s, 0.6, 1.6, 12, 5, ["NAME 1: background, what they built", "NAME 2: background, what they built", "NAME 3: background, what they built", "NAME 4: background, what they built"], 28)
out = ROOT / "story" / "Floxland_Track1.pptx"; prs.save(out); print("saved", out, len(prs.slides), "slides")
