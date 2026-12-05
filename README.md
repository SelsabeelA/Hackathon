# Floxland Stress Test (Fixathon, Track 1 Alternative B)

Generate synthetic road-crossing wildlife clips across lighting and weather conditions,
run an off-the-shelf detector on them and on real footage, and measure where detection
breaks and how much warning time it gives before the animal reaches the road.

## Folders (one owner each, to avoid merge conflicts)
- `generation/`  clip generation (Wan2.1 or Blender fallback)
- `data/`        scenario matrix, real-data notes, links to Drive
- `eval/`        detector pipeline and metrics
- `results/`     final CSV and charts (small files only)
- `story/`       deck notes, voiceover script

## Rules
- Commit small and often to `main`; stay in your own folder.
- No videos, images or model weights in git; use the Drive folder.
- No keys in the repo; use a local `.env`.
- Synthetic data is never presented as real observations.

## How to run
TBD (eval team fills in)
