"""Run an off-the-shelf detector on clips and measure detection + warning time.

Still images (.jpg/.png) count as 1-frame clips. Clips must be named <lighting>_<weather>_<n>.<ext> (e.g. night_rain_2.mp4).
Usage:
  python eval/run_eval.py --clips path/to/synthetic --out results/synthetic.csv
  python eval/run_eval.py --clips path/to/real      --out results/real.csv

Metrics per clip:
  detect_rate   fraction of sampled frames with an animal detection
  t_first       time (s) of first detection (None if never detected)
  t_cross       time (s) animal's box bottom first reaches the road line
                (road line = --road_y fraction of frame height; optional override
                in a labels CSV with columns: clip,t_cross)
  warning_s     t_cross - t_first (None if either is missing)
Note: COCO YOLO has no lynx/moose class, so ANY animal class counts as a detection.
"""
import argparse, pathlib, csv
import cv2, pandas as pd
from ultralytics import YOLO

# COCO animal classes: bird..giraffe
ANIMALS = set(range(14, 24))

IMG = {".jpg", ".jpeg", ".png"}

def process_image(model, path, conf):
    r = model(cv2.imread(str(path)), verbose=False, conf=conf)[0]
    hit = any(int(b.cls) in ANIMALS for b in r.boxes)
    return dict(frames=1, detect_rate=float(hit), t_first=0.0 if hit else None, t_cross=None)

def process(model, path, road_y, step, conf):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    n = hits = idx = 0
    t_first = t_cross = None
    while True:
        ok, frame = cap.read()
        if not ok: break
        if idx % step == 0:
            n += 1
            r = model(frame, verbose=False, conf=conf)[0]
            boxes = [b for b in r.boxes if int(b.cls) in ANIMALS]
            if boxes:
                hits += 1
                t = idx / fps
                if t_first is None: t_first = t
                bottom = max(float(b.xyxy[0][3]) for b in boxes)
                if t_cross is None and bottom >= road_y * h: t_cross = t
        idx += 1
    cap.release()
    return dict(frames=n, detect_rate=hits / n if n else 0, t_first=t_first, t_cross=t_cross)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clips", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="yolov8m.pt")
    ap.add_argument("--road_y", type=float, default=0.8)
    ap.add_argument("--step", type=int, default=3, help="sample every Nth frame")
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--labels", default=None)
    a = ap.parse_args()

    labels = {}
    if a.labels:
        labels = {r["clip"]: float(r["t_cross"]) for r in csv.DictReader(open(a.labels))}
    model = YOLO(a.model)
    rows = []
    for p in sorted(pathlib.Path(a.clips).glob("*")):
        if p.suffix.lower() not in {".mp4", ".mov", ".avi", ".mkv", ".webm"} | IMG: continue
        parts = p.stem.split("_")
        res = (process_image(model, p, a.conf) if p.suffix.lower() in IMG
               else process(model, p, a.road_y, a.step, a.conf))
        if p.stem in labels: res["t_cross"] = labels[p.stem]
        res.update(clip=p.stem, lighting=parts[0], weather=parts[1] if len(parts) > 1 else "")
        res["warning_s"] = (res["t_cross"] - res["t_first"]
                            if res["t_cross"] is not None and res["t_first"] is not None else None)
        rows.append(res); print(res)
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(a.out, index=False)

if __name__ == "__main__":
    main()
