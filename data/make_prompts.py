"""Build the scenario matrix and one video-generation prompt per condition.

Usage: python data/make_prompts.py --species lynx
Writes data/scenario_matrix.csv and data/prompts.md
"""
import argparse, csv, itertools, pathlib

LIGHTING = {
    "day": "bright daylight",
    "dusk": "dim dusk light, long shadows",
    "night": "night, infrared trail camera look, black and white, harsh flash",
}
WEATHER = {
    "clear": "clear weather",
    "rain": "heavy rain, wet road, rain streaks",
    "fog": "dense fog, low visibility",
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--species", default="lynx")
    ap.add_argument("--clips", type=int, default=3, help="clips per condition")
    a = ap.parse_args()
    out = pathlib.Path(__file__).parent
    rows = []
    for (l, ld), (w, wd) in itertools.product(LIGHTING.items(), WEATHER.items()):
        prompt = (f"Static wildlife trail camera footage, fixed camera, forest road in Sweden. "
                  f"A {a.species} walks out of the trees toward the road and crosses it. "
                  f"{ld}, {wd}. Realistic, low-quality trail camera video.")
        rows.append({"lighting": l, "weather": w, "species": a.species,
                     "clips": a.clips, "prompt": prompt})
    with open(out / "scenario_matrix.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=rows[0].keys()); wr.writeheader(); wr.writerows(rows)
    with open(out / "prompts.md", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(f"## {r['lighting']}_{r['weather']}\n{r['prompt']}\n\n")
    print(f"{len(rows)} conditions x {a.clips} clips = {len(rows)*a.clips} clips")

if __name__ == "__main__":
    main()
