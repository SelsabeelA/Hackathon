"""Record the LIVE Streamlit dashboard (http://localhost:8501) and mux the narration from demo/floxland_demo.mp4.
Run: python demo/record_dashboard.py   (dashboard must be running; run demo/make_demo.py first for the audio)
Output: demo/floxland_live_demo.mp4"""
import pathlib, subprocess, time
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
D, TMP = ROOT / "demo", ROOT / "demo" / "tmp"
URL = "http://localhost:8501"
GALLERY = "Try it: one photo under all 9 conditions"

def ffdur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout.strip())

# segment lengths = narration segments from the slideshow build
seg = [ffdur(TMP / f"s{i}.mp4") for i in range(1, 6)]
total = sum(seg); print("segments", [round(x, 1) for x in seg], "total", round(total, 1))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(D / "floxland_demo.mp4"), "-vn", "-c:a", "aac", str(TMP / "narration.m4a")], check=True)

def ready(page, timeout=180000):
    page.get_by_text(GALLERY).wait_for(timeout=timeout)
    page.get_by_text("Running detector").wait_for(state="detached", timeout=timeout)
    page.locator("[data-testid='stImage'] img").nth(8).wait_for(timeout=timeout)

def goto(page, text):
    page.get_by_text(text).first.scroll_into_view_if_needed(); page.evaluate("window.scrollBy(0, 0)")

with sync_playwright() as p:
    b = p.chromium.launch()
    # warm-up: fill the detector cache for photos 1-5 so the recording never stalls
    w = b.new_context(viewport={"width": 1280, "height": 720}); pg = w.new_page(); pg.goto(URL); ready(pg)
    for _ in range(4):
        pg.locator("[data-testid=stSlider] input[type=range]").first.focus(); pg.keyboard.press("ArrowRight"); time.sleep(1.0); ready(pg)
    w.close()

    ctx = b.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=str(TMP), record_video_size={"width": 1280, "height": 720})
    t_ctx = time.time(); pg = ctx.new_page(); pg.goto(URL); ready(pg)
    pg.get_by_text("Floxland Stress Test").first.scroll_into_view_if_needed()
    t0 = time.time(); offset = t0 - t_ctx
    def until(t):  # sleep until t seconds after t0
        d = t - (time.time() - t0)
        if d > 0: time.sleep(d)
    # seg1: top of page, tiles + table
    until(seg[0] * 0.5); pg.mouse.wheel(0, 250)
    until(seg[0])
    # seg2: scroll to the gallery
    s2 = seg[0]; pg.get_by_text(GALLERY).scroll_into_view_if_needed(); pg.mouse.wheel(0, 60)
    until(s2 + seg[1])
    # seg3: back up to the results table
    s3 = s2 + seg[1]; pg.get_by_text("Detection rate by condition").scroll_into_view_if_needed()
    until(s3 + seg[2])
    # seg4: gallery, step through photos live
    s4 = s3 + seg[2]; pg.get_by_text(GALLERY).scroll_into_view_if_needed(); pg.mouse.wheel(0, 60)
    sl = pg.locator("[data-testid=stSlider] input[type=range]").first
    for k in range(3):
        until(s4 + 1.5 + k * (seg[3] - 2.5) / 3); sl.focus(); pg.keyboard.press("ArrowRight")
    until(s4 + seg[3])
    # seg5: limits
    pg.get_by_text("Limits (read before quoting numbers)").scroll_into_view_if_needed(); pg.get_by_text("Limits (read before quoting numbers)").click()
    until(total + 0.3)
    vid = pg.video.path(); ctx.close(); b.close()

out = D / "floxland_live_demo.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{offset:.2f}", "-i", str(vid), "-i", str(TMP / "narration.m4a"),
                "-map", "0:v", "-map", "1:a", "-vf", "scale=1280:720,fps=25", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                "-t", f"{total:.2f}", str(out)], check=True)
print("saved", out, "duration", round(ffdur(out), 1), "s")
