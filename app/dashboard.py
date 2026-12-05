"""Floxland Stress Test dashboard. Run: streamlit run app/dashboard.py
Reads results/synthetic.csv (and optional results/real.csv, results/vlm_filter.csv)
produced by eval/run_eval.py and eval/vlm_filter.py. Shows nothing invented."""
import pathlib
import pandas as pd, streamlit as st

R = pathlib.Path(__file__).resolve().parent.parent / "results"
L, W = ["day", "dusk", "night"], ["clear", "rain", "fog"]
st.set_page_config(page_title="Floxland Stress Test", layout="wide")
st.title("Floxland Stress Test")
st.caption("Where does an off-the-shelf wildlife detector break, and how much warning does it give before an animal reaches the road? Synthetic clips are AI-generated, not real observations.")

def load(name):
    p = R / name
    return pd.read_csv(p) if p.exists() else None

syn, real, vlm = load("synthetic.csv"), load("real.csv"), load("vlm_filter.csv")
if syn is None:
    st.warning("No results yet. Run eval/run_eval.py on the generated clips first.")
    st.stop()

def grid(df, col):
    return df.pivot_table(index="lighting", columns="weather", values=col, aggfunc="mean").reindex(index=L, columns=W)

c1, c2 = st.columns(2)
with c1:
    st.subheader("Detection rate by condition")
    st.dataframe(grid(syn, "detect_rate").style.format("{:.0%}").background_gradient(cmap="RdYlGn", vmin=0, vmax=1))
with c2:
    st.subheader("Warning time before road (s)")
    st.dataframe(grid(syn, "warning_s").style.format("{:.1f}").background_gradient(cmap="Blues"))

if real is not None:
    st.subheader("Synthetic vs real (mean detection rate)")
    cmp = pd.DataFrame({"synthetic": syn.groupby("lighting").detect_rate.mean(),
                        "real": real.groupby("lighting").detect_rate.mean()}).reindex(L)
    st.bar_chart(cmp)
if vlm is not None:
    st.subheader("AI quality filter (VLM) pass rate")
    st.dataframe(vlm.groupby(["lighting", "weather"])["pass"].mean().unstack().reindex(index=L, columns=W).style.format("{:.0%}"))
st.subheader("Per-clip data"); st.dataframe(syn)
