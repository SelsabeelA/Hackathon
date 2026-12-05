"""Use a Nebius Token Factory vision model to quality-check generated clips.

For each clip, sample frames and ask the model whether the frame shows the target
species in trail-camera style footage with the expected lighting/weather.

Usage:
  python eval/vlm_filter.py --clips path/to/synthetic --species lynx --out results/vlm_filter.csv
Clip names: <lighting>_<weather>_<n>.mp4 ; a clip passes if the animal is visible in
at least half of the sampled frames and the style looks like a trail camera.
Needs NEBIUS_API_TOKEN_KEY (Token Factory) in .env.
"""
import argparse, base64, json, pathlib, re, urllib.request
import cv2, pandas as pd
from dotenv import dotenv_values

BASE = "https://api.tokenfactory.nebius.com/v1"
ROOT = pathlib.Path(__file__).resolve().parent.parent

def ask(key, model, img_bgr, question):
    ok, buf = cv2.imencode(".jpg", img_bgr)
    url = "data:image/jpeg;base64," + base64.b64encode(buf.tobytes()).decode()
    body = {"model": model, "temperature": 0, "max_tokens": 200, "messages": [{"role": "user", "content": [
        {"type": "text", "text": question}, {"type": "image_url", "image_url": {"url": url}}]}]}
    req = urllib.request.Request(BASE + "/chat/completions", json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    txt = json.load(urllib.request.urlopen(req, timeout=90))["choices"][0]["message"]["content"]
    m = re.search(r"\{.*\}", txt, re.S)
    return json.loads(m.group(0)) if m else {}

def frames(path, n):
    cap = cv2.VideoCapture(str(path)); total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); out = []
    for i in range(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((i + 0.5) * total / n))
        ok, f = cap.read()
        if ok: out.append(f)
    cap.release(); return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clips", required=True); ap.add_argument("--species", default="lynx")
    ap.add_argument("--out", default="results/vlm_filter.csv")
    ap.add_argument("--model", default="google/gemma-3-27b-it"); ap.add_argument("--n", type=int, default=4)
    a = ap.parse_args()
    key = dotenv_values(ROOT / ".env").get("NEBIUS_API_TOKEN_KEY") or dotenv_values(ROOT / ".env")["NEBIUS_API_KEY"]
    q = (f'Answer with JSON only: {{"animal_visible": true/false, "is_{a.species}": true/false, '
         f'"trail_camera_style": true/false, "on_or_near_road": true/false}}. '
         f"Does this frame show a {a.species}?")
    rows = []
    for p in sorted(pathlib.Path(a.clips).glob("*")):
        if p.suffix.lower() not in {".mp4", ".mov", ".avi", ".mkv", ".webm"}: continue
        res = [ask(key, a.model, f, q) for f in frames(p, a.n)]
        c = lambda k: sum(bool(r.get(k)) for r in res) / max(len(res), 1)
        parts = p.stem.split("_")
        row = dict(clip=p.stem, lighting=parts[0], weather=parts[1] if len(parts) > 1 else "",
                   animal=c("animal_visible"), species=c(f"is_{a.species}"),
                   trailcam=c("trail_camera_style"), road=c("on_or_near_road"))
        row["pass"] = row["animal"] >= 0.5 and row["trailcam"] >= 0.5
        rows.append(row); print(row)
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(a.out, index=False)

if __name__ == "__main__":
    main()
