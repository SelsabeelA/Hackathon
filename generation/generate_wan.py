"""Generate synthetic trail-camera clips with Wan2.1 (1.3B) via diffusers.

Run on a GPU (Kaggle T4/P100 notebook, Colab, or Nebius). Not for the local CPU machine.

Kaggle setup (first cells):
  !pip install -q diffusers transformers accelerate imageio imageio-ffmpeg ftfy pandas
  import os; os.environ["HF_TOKEN"] = "<your token>"   # or use Kaggle Secrets
  !git clone https://github.com/SelsabeelA/Hackathon.git && cd Hackathon
  !python generation/generate_wan.py --clips 1 --out /kaggle/working/synthetic

Output files are named <lighting>_<weather>_<n>.mp4 so eval/run_eval.py can read them.
"""
import argparse, csv, pathlib, torch
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.utils import export_to_video

DEFAULT_MODEL = "Wan-AI/Wan2.1-T2V-1.3B-Diffusers"  # try Wan-AI/Wan2.1-T2V-14B-Diffusers on an H100
NEG = "static image, blurry, cartoon, painting, text, watermark, deformed, extra limbs"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default="data/scenario_matrix.csv")
    ap.add_argument("--out", default="synthetic")
    ap.add_argument("--clips", type=int, default=1, help="clips per condition")
    ap.add_argument("--frames", type=int, default=49)   # ~3s at 16 fps; must be 4k+1
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--no_offload", action="store_true", help="keep model on GPU (use on 40GB+ cards)")
    ap.add_argument("--only", default=None, help="e.g. night_rain to run one condition")
    a = ap.parse_args()

    vae = AutoencoderKLWan.from_pretrained(a.model, subfolder="vae", torch_dtype=torch.float32)
    pipe = WanPipeline.from_pretrained(a.model, vae=vae, torch_dtype=torch.bfloat16)
    if a.no_offload: pipe.to("cuda")
    else: pipe.enable_model_cpu_offload()  # keeps VRAM low enough for a 16GB card

    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for row in csv.DictReader(open(a.matrix, encoding="utf-8")):
        name = f"{row['lighting']}_{row['weather']}"
        if a.only and a.only != name: continue
        for i in range(1, a.clips + 1):
            dest = out / f"{name}_{i}.mp4"
            if dest.exists(): continue
            g = torch.Generator("cpu").manual_seed(1000 * i + hash(name) % 1000)
            frames = pipe(prompt=row["prompt"], negative_prompt=NEG, height=480, width=832,
                          num_frames=a.frames, num_inference_steps=a.steps,
                          guidance_scale=5.0, generator=g).frames[0]
            export_to_video(frames, str(dest), fps=16)
            print("saved", dest, flush=True)

if __name__ == "__main__":
    main()
