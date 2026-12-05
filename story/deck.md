# Deck (Google Slides). Name: <TeamName>_Floxland_Track1. Numbers are real; keep the caveats.

**Slide 1 Title:** Floxland Stress Test: where do wildlife detectors fail? One line: "We simulate the rare conditions detectors never saw and measure when they break."

**Slide 2 Problem:** Animals on roads and rails endanger people and wildlife. Detection models need footage of rare conditions (night, rain, fog) that barely exists, so nobody knows where they fail until it matters. Real rare events cannot be collected on demand.

**Slide 3 Solution:** 40 real CC-licensed photos of wild cats of genus Lynx (18 bobcats, 9 Canada lynx, 9 Eurasian-type lynx incl. European and Himalayan, 4 Iberian lynx; iNaturalist, attribution in data/real/attribution.csv) -> OpenCV simulates 3 lighting x 3 weather conditions (360 images) -> YOLOv8m detector -> detection rate per condition. AI role: Claude wrote and ran the pipeline; YOLOv8 is the detector. Results: real photos 97.5% (39/40); clear day 98%, night+clear 88%, day+rain 78%, dusk+rain 68%, night+rain 28%, fog 88-95%.
Limits (state them): conditions are SIMULATED on real photos, not generated video or real rain; iNaturalist photos are not camera-trap images and mix several species; COCO YOLO has no lynx class, so any animal class counts; one image = one trial, small sample.

**Slide 4 Demo:** embed the video; repo link https://github.com/SelsabeelA/Hackathon

**Slide 5 Impact and next steps:** Teams can stress-test a detector before deploying it near roads, rails and airports. Flox could use the blind spots found (night + rain) to request targeted data. Next: real rain and fog footage, generated video (Wan2.1) for motion and warning time, a wildlife-specific detector such as MegaDetector, and fine-tuning on the failure cases.

**Slide 6 Team:** names, backgrounds, who did what.
