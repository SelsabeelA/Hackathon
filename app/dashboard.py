"""Floxland Stress Test dashboard. Run: streamlit run app/dashboard.py
Reads results/synthetic.csv + results/real.csv (from eval/run_eval.py). Nothing here is invented."""
import pathlib
import cv2, pandas as pd, streamlit as st

ROOT = pathlib.Path(__file__).resolve().parent.parent
R, AUG = ROOT / "results", ROOT / "data" / "augmented"
L, W = ["day", "dusk", "night"], ["clear", "rain", "fog"]
ANIMALS = set(range(14, 24))  # COCO animal classes

st.set_page_config(page_title="Floxland Stress Test", layout="wide")
st.title("Floxland Stress Test")
st.caption("Where does an off-the-shelf wildlife detector break? 40 real photos of wild cats of genus Lynx (bobcat, Canada, Eurasian and Iberian lynx; iNaturalist, CC-licensed) "
           "with SIMULATED lighting and weather (OpenCV), tested with YOLOv8m. Simulated conditions are not real rain or fog.")

syn = pd.read_csv(R / "synthetic.csv") if (R / "synthetic.csv").exists() else None
real = pd.read_csv(R / "real.csv") if (R / "real.csv").exists() else None
if syn is None:
    st.warning("No results yet. Run eval/run_eval.py first."); st.stop()

grid = syn.pivot_table(index="lighting", columns="weather", values="detect_rate", aggfunc="mean").reindex(index=L, columns=W)
worst = grid.stack().idxmin(); best = grid.stack().idxmax()
c1, c2, c3 = st.columns(3)
if real is not None:
    c1.metric("Real photos (baseline)", f"{real.detect_rate.mean():.0%}", f"{int(real.detect_rate.sum())} of {len(real)} detected", delta_color="off")
c2.metric(f"Best: {best[0]} + {best[1]}", f"{grid.loc[best]:.0%}")
c3.metric(f"Worst: {worst[0]} + {worst[1]}", f"{grid.loc[worst]:.0%}")

left, right = st.columns([3, 2])
with left:
    st.subheader("Detection rate by condition")
    st.dataframe(grid.style.format("{:.0%}").background_gradient(cmap="RdYlGn", vmin=0, vmax=1), width="stretch")
with right:
    st.subheader("By weather (avg over lighting)")
    st.bar_chart(grid.mean(axis=0).reindex(W))

@st.cache_resource
def model():
    from ultralytics import YOLO
    return YOLO("yolov8m.pt")

@st.cache_data(show_spinner=False)
def detect_all(n):
    out = {}
    for l in L:
        for w in W:
            p = AUG / f"{l}_{w}_{n}.jpg"
            if not p.exists(): continue
            img = cv2.imread(str(p)); r = model()(img, verbose=False, conf=0.25)[0]
            hit = False
            for b in r.boxes:
                if int(b.cls) in ANIMALS:
                    hit = True; x1, y1, x2, y2 = map(int, b.xyxy[0])
                    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 4)
            out[(l, w)] = (cv2.cvtColor(img, cv2.COLOR_BGR2RGB), hit)
    return out

st.subheader("Try it: one photo under all 9 conditions (live detection)")
n = st.slider("Photo number", 1, 40, 1)
if not AUG.exists():
    st.info("Run data/augment.py to create the simulated images.")
else:
    with st.spinner("Running detector..."):
        res = detect_all(n)
    for l in L:
        cols = st.columns(3)
        for col, w in zip(cols, W):
            if (l, w) in res:
                img, hit = res[(l, w)]
                col.image(img, caption=f"{l} + {w}: {'DETECTED' if hit else 'MISSED'}", width="stretch")
with st.expander("Limits (read before quoting numbers)"):
    st.write("Conditions are simulated on real photos, not generated video or real weather. iNaturalist photos are not "
             "camera-trap images. COCO YOLO has no lynx class, so any animal class counts as a detection. "
             "One image = one trial; the sample is small.")
