# Deck outline (Google Slides, name it <TeamName>_Floxland_Track1). Fill <> from real results.

**Slide 1 Title**: Floxland Stress Test: finding where wildlife detectors fail. One sentence: "We generate the rare footage that detectors need and measure how much warning they give."

**Slide 2 Problem**: Animals on roads and rails endanger people and wildlife. Detection models need rare footage (night, rain, fog) that barely exists. Hard because real rare events cannot be collected on demand.

**Slide 3 Solution**: Wan2.1 video generation (<N> clips, 9 conditions) -> VLM quality filter (Nebius Token Factory, gemma-3-27b) -> YOLO detection -> metrics: detection rate and warning time. Real comparison set: <M> images from <source>. State limits: COCO YOLO has no <species> class (any animal counts), synthetic motion can look unnatural.

**Slide 4 Demo**: embed video + repo link https://github.com/SelsabeelA/Hackathon

**Slide 5 Impact / next steps**: Teams can test detectors before deployment; Flox could request targeted synthetic data for found weaknesses; next: fine-tune on failure cases, compare with real Flox footage, MegaDetector. Honest note: <sample size>, results are indicative only.

**Slide 6 Team**: names, backgrounds, who did what.
