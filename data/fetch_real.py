"""Download CC-licensed research-grade iNaturalist photos as the REAL comparison set.
Usage: python data/fetch_real.py --taxon "Lynx lynx" --n 40 --out data/real
Writes images + data/real/attribution.csv (observer, licence, URL) for the deck.
These are citizen-science photos, NOT camera-trap footage: say so in the deck."""
import argparse, csv, json, pathlib, urllib.parse, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--taxon", default="Lynx lynx"); ap.add_argument("--n", type=int, default=40)
ap.add_argument("--out", default="data/real")
a = ap.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
q = urllib.parse.urlencode({"taxon_name": a.taxon, "quality_grade": "research", "photos": "true",
                            "photo_license": "cc-by,cc-by-nc,cc0", "per_page": 100, "order_by": "votes"})
req = urllib.request.Request("https://api.inaturalist.org/v1/observations?" + q, headers={"User-Agent": "fixathon-student-project"})
data = json.load(urllib.request.urlopen(req, timeout=30))
rows = []
keep = [o for o in data["results"] if o["taxon"]["name"].startswith("Lynx ")][:a.n]  # genus Lynx only (drops spiders, other cats)
for i, o in enumerate(keep):
    p = o["photos"][0]; url = p["url"].replace("square", "large")
    dest = out / f"real_unknown_{i+1}.jpg"
    try:
        urllib.request.urlretrieve(url, dest)
    except Exception as e:
        print("skip", url, e); continue
    rows.append({"file": dest.name, "licence": p.get("license_code"), "attribution": p.get("attribution"),
                 "observation": o.get("uri"), "taxon": o["taxon"]["name"], "common_name": o["taxon"].get("preferred_common_name")})
with open(out / "attribution.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["file", "licence", "attribution", "observation", "taxon", "common_name"]); w.writeheader(); w.writerows(rows)
print("downloaded", len(rows), "of", len(keep))
