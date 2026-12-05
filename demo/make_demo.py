"""Build demo/floxland_demo.mp4 (slides from real results + Windows TTS voiceover).
Run from the repo root: python demo/make_demo.py"""
import pathlib, subprocess, cv2, numpy as np, pandas as pd
from PIL import Image, ImageDraw, ImageFont
from ultralytics import YOLO

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "demo"; TMP = OUT / "tmp"; TMP.mkdir(exist_ok=True, parents=True)
AUG, RES = ROOT / "data" / "augmented", ROOT / "results"
W_, H_ = 1280, 720
BG, FG, ACC, RED, GRN = (14, 26, 20), (240, 244, 240), (120, 200, 150), (230, 90, 80), (90, 210, 120)
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)
L, W = ["day", "dusk", "night"], ["clear", "rain", "fog"]


syn = pd.read_csv(RES / "synthetic.csv"); real = pd.read_csv(RES / "real.csv")
grid = syn.pivot_table(index="lighting", columns="weather", values="detect_rate", aggfunc="mean").reindex(index=L, columns=W)
REAL_PCT = round(real.detect_rate.mean() * 100)
NR_PCT = round(grid.loc["night", "rain"] * 100)
VOICE = [
 "Flox keeps wildlife and people safe near roads. But footage of a lynx crossing at night in the rain is almost impossible to collect. So where does a detector fail?",
 "We took forty real photos of lynx and bobcats and simulated day, dusk and night, in clear weather, rain and fog. That's three hundred sixty test images.",
 f"An off the shelf detector found the animal {REAL_PCT} percent of the time on the real photos. Fog barely matters, but rain is a real blind spot.",
 f"Same photo, same detector. In clear daylight, the animal is found. At night in the rain, it's missed. Across all photos, detection drops to {NR_PCT} percent.",
 "Floxland turns simulated conditions into a stress test, so teams can find a detector's blind spots before deploying it near roads. Next step: real rain and fog footage.",
]
model = YOLO(str(ROOT / "yolov8m.pt"))

def detect(path):
    img = cv2.imread(str(path)); r = model(img, verbose=False, conf=0.25)[0]; hit = False
    for b in r.boxes:
        if 14 <= int(b.cls) <= 23:
            hit = True; x1, y1, x2, y2 = map(int, b.xyxy[0]); cv2.rectangle(img, (x1, y1), (x2, y2), (90, 210, 120), 5)
    return Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), hit

# pick a photo found in clear daylight but missed at night + rain
d = syn.set_index("clip").detect_rate
cands = [n for n in range(1, 41) if d.get(f"day_clear_{n}", 0) == 1 and d.get(f"night_rain_{n}", 1) == 0 and d.get(f"day_rain_{n}", 0) == 1]
N = cands[0] if cands else 1
print("demo photo", N)
tiles = {(l, w): detect(AUG / f"{l}_{w}_{N}.jpg") for l in L for w in W}

def canvas(title, sub=None):
    im = Image.new("RGB", (W_, H_), BG); dr = ImageDraw.Draw(im)
    dr.text((60, 40), title, font=F(46, True), fill=FG)
    if sub: dr.text((60, 105), sub, font=F(26), fill=ACC)
    return im, dr

def fit(img, w, h):
    img = img.copy(); img.thumbnail((w, h)); return img

slides = []
# 1 title
im, dr = canvas("Floxland Stress Test", "Where do wildlife detectors fail?")
dr.text((60, 190), "Real lynx and bobcat photos  +  simulated night, rain and fog", font=F(30), fill=FG)
dr.text((60, 240), "Detector: YOLOv8   |   Data: iNaturalist (CC-licensed)", font=F(24), fill=ACC)
p = fit(tiles[("day", "clear")][0], 560, 380); im.paste(p, (W_ - 60 - p.width, 300))
dr.text((60, 560), "Track 1, Alternative B", font=F(26), fill=ACC); slides.append(im)
# 2 grid of 9
im, dr = canvas("1 photo  >  9 conditions  >  detector", "Simulated with OpenCV on a real photo")
tw, th = 250, 140
for i, l in enumerate(L):
    for j, w in enumerate(W):
        t, hit = tiles[(l, w)]; t = fit(t, tw, th)
        x, y = 250 + j * (tw + 70), 150 + i * (th + 48)
        im.paste(t, (x, y)); dr.text((x, y + th + 4), f"{l} + {w}: " + ("detected" if hit else "MISSED"), font=F(20), fill=GRN if hit else RED)
slides.append(im)
# 3 heatmap
im, dr = canvas("Detection rate by condition", "360 simulated images, YOLOv8m")
cw, ch, x0, y0 = 150, 110, 280, 190
for j, w in enumerate(W): dr.text((x0 + j * cw + 40, y0 - 40), w, font=F(26, True), fill=FG)
for i, l in enumerate(L):
    dr.text((90, y0 + i * ch + 38), l, font=F(26, True), fill=FG)
    for j, w in enumerate(W):
        v = grid.loc[l, w]; col = (int(230 - 140 * v), int(80 + 130 * v), 90)
        dr.rectangle([x0 + j * cw, y0 + i * ch, x0 + (j + 1) * cw - 6, y0 + (i + 1) * ch - 6], fill=col)
        dr.text((x0 + j * cw + 30, y0 + i * ch + 32), f"{v:.0%}", font=F(38, True), fill=(10, 10, 10))
dr.text((780, 200), f"Real photos: {real.detect_rate.mean():.0%}", font=F(44, True), fill=ACC)
dr.text((780, 262), f"({int(real.detect_rate.sum())} of {len(real)} detected)", font=F(26), fill=FG)
dr.text((780, 360), "Night + rain:", font=F(34), fill=FG)
dr.text((780, 410), f"{grid.loc['night','rain']:.0%}", font=F(90, True), fill=RED); slides.append(im)
# 4 before / after
im, dr = canvas("Same photo, same detector", "Clear daylight vs night + rain")
for k, (key, lab) in enumerate([(("day", "clear"), "DAY + CLEAR"), (("night", "rain"), "NIGHT + RAIN")]):
    t, hit = tiles[key]; t = fit(t, 580, 400); x = 60 + k * 620
    im.paste(t, (x, 190)); dr.text((x, 600), lab + ": " + ("DETECTED" if hit else "MISSED"), font=F(34, True), fill=GRN if hit else RED)
slides.append(im)
# 5 impact
im, dr = canvas("Why it matters", None)
for k, line in enumerate(["Find a detector's blind spots BEFORE it is deployed near roads and rails",
                          "Rain is the weak spot: ask for targeted data to fix it",
                          "Next: real rain and fog footage, generated video, wildlife-specific detector"]):
    dr.text((60, 150 + k * 90), "-  " + line, font=F(32), fill=FG)
dr.text((60, 500), "Honest limits: conditions are SIMULATED on real photos (not real weather);", font=F(24), fill=ACC)
dr.text((60, 535), "iNaturalist photos, not camera traps; small sample; any animal class counts.", font=F(24), fill=ACC)
dr.text((60, 640), "github.com/SelsabeelA/Hackathon", font=F(28, True), fill=FG); slides.append(im)

segs = []
for i, (im, text) in enumerate(zip(slides, VOICE), 1):
    png, txt, wav, mp4 = TMP / f"s{i}.png", TMP / f"s{i}.txt", TMP / f"s{i}.wav", TMP / f"s{i}.mp4"
    im.save(png); txt.write_text(text, encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-File", str(OUT / "tts.ps1"), "-TextFile", str(txt), "-OutWav", str(wav), "-Rate", "2"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(png), "-i", str(wav), "-c:v", "libx264", "-tune", "stillimage",
                    "-pix_fmt", "yuv420p", "-vf", "fps=25", "-c:a", "aac", "-b:a", "160k", "-af", "apad=pad_dur=0.4", "-shortest", str(mp4)], check=True)
    segs.append(mp4)
lst = TMP / "list.txt"; lst.write_text("".join(f"file '{s.as_posix()}'\n" for s in segs))
final = OUT / "floxland_demo.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(final)], check=True)
dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)], capture_output=True, text=True).stdout.strip()
print("saved", final, "duration", dur, "s")
