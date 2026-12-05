"""Generate clips by calling a public Hugging Face Wan2.1 Space (no local GPU needed).
Usage: python generation/generate_space.py --only night_rain --clips 1 --out synthetic
Slow and rate-limited (shared GPU queue). Clips are saved as <lighting>_<weather>_<n>.mp4."""
import argparse, csv, pathlib, shutil
from gradio_client import Client
from dotenv import dotenv_values

ap = argparse.ArgumentParser()
ap.add_argument("--space", default="fffiloni/Wan2.1"); ap.add_argument("--matrix", default="data/scenario_matrix.csv")
ap.add_argument("--out", default="synthetic"); ap.add_argument("--clips", type=int, default=1)
ap.add_argument("--only", default=None)
a = ap.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
client = Client(a.space, token=dotenv_values('.env').get('HF_TOKEN') or None, verbose=False)
for row in csv.DictReader(open(a.matrix, encoding="utf-8")):
    name = f"{row['lighting']}_{row['weather']}"
    if a.only and a.only != name: continue
    for i in range(1, a.clips + 1):
        dest = out / f"{name}_{i}.mp4"
        if dest.exists(): continue
        try:
            res = client.predict(prompt=row["prompt"], api_name="/infer")
            src = res["video"] if isinstance(res, dict) else res
            shutil.copy(src, dest); print("saved", dest, flush=True)
        except Exception as e:
            print("FAILED", name, i, str(e)[:300], flush=True)
