"""Simulate lighting x weather conditions on real photos with OpenCV (no GPU).
Usage: python data/augment.py --src data/real --out data/augmented
Output names: <lighting>_<weather>_<n>.jpg so eval/run_eval.py can group them.
These are SIMULATED conditions applied to real photos, not generated footage."""
import argparse, pathlib, cv2, numpy as np

rng = np.random.default_rng(0)

def lighting(img, kind):
    if kind == "day": return img
    f = img.astype(np.float32) / 255
    if kind == "dusk":
        f = f ** 1.6 * 0.75; f[..., 2] *= 1.15; f[..., 0] *= 0.85           # darker, warm tint (BGR)
    else:  # night: infrared trail-camera look
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        g = g ** 2.2 * 0.8
        h, w = g.shape; y, x = np.ogrid[:h, :w]
        vig = 1 - 0.6 * (((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / 2
        g = np.clip(g * vig + rng.normal(0, 0.03, g.shape), 0, 1)
        f = np.dstack([g, g, g])
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)

def weather(img, kind):
    if kind == "clear": return img
    h, w = img.shape[:2]
    if kind == "fog":
        haze = np.full_like(img, 200)
        grad = np.linspace(0.65, 0.35, h, dtype=np.float32)[:, None, None]   # denser far away (top)
        return (img * (1 - grad) + haze * grad).astype(np.uint8)
    # rain: streak layer + slight blur and contrast loss
    layer = np.zeros((h, w), np.uint8)
    for _ in range(int(h * w / 600)):
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h)); l = int(rng.integers(10, 30))
        cv2.line(layer, (x, y), (x - l // 4, y + l), 255, 1)
    layer = cv2.GaussianBlur(layer, (3, 3), 0)
    out = cv2.GaussianBlur(img, (5, 5), 0).astype(np.float32) * 0.85
    out = out + layer[..., None].astype(np.float32) * 0.5
    return np.clip(out, 0, 255).astype(np.uint8)

ap = argparse.ArgumentParser(); ap.add_argument("--src", default="data/real"); ap.add_argument("--out", default="data/augmented")
a = ap.parse_args(); out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
for i, p in enumerate(sorted(pathlib.Path(a.src).glob("*.jpg")), 1):
    img = cv2.imread(str(p))
    if img is None: continue
    img = cv2.resize(img, (960, int(img.shape[0] * 960 / img.shape[1])))
    for l in ["day", "dusk", "night"]:
        for w in ["clear", "rain", "fog"]:
            cv2.imwrite(str(out / f"{l}_{w}_{i}.jpg"), weather(lighting(img, l), w))
print("done", len(list(out.glob('*.jpg'))), "images")
