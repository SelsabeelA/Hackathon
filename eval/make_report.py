"""Turn eval CSVs into charts. Usage: python eval/make_report.py results/synthetic.csv [results/real.csv]"""
import sys, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns

order_l, order_w = ["day", "dusk", "night"], ["clear", "rain", "fog"]
df = pd.read_csv(sys.argv[1])
pv = df.pivot_table(index="lighting", columns="weather", values="detect_rate", aggfunc="mean")
pv = pv.reindex(index=order_l, columns=order_w)
plt.figure(figsize=(5, 3.5))
sns.heatmap(pv, annot=True, fmt=".2f", vmin=0, vmax=1, cmap="RdYlGn")
plt.title("Detection rate (simulated conditions)"); plt.tight_layout()
plt.savefig("results/detection_heatmap.png", dpi=150)

if df["warning_s"].notna().any():
    w = df.pivot_table(index="lighting", columns="weather", values="warning_s", aggfunc="mean")
    w = w.reindex(index=order_l, columns=order_w)
    plt.figure(figsize=(5, 3.5))
    sns.heatmap(w, annot=True, fmt=".1f", cmap="Blues")
    plt.title("Warning time before road (s)"); plt.tight_layout()
    plt.savefig("results/warning_heatmap.png", dpi=150)

if len(sys.argv) > 2:
    real = pd.read_csv(sys.argv[2])
    print("Real mean detect_rate by lighting:\n", real.groupby("lighting").detect_rate.mean())
    print("Synthetic mean detect_rate by lighting:\n", df.groupby("lighting").detect_rate.mean())
print(pv.round(2))
