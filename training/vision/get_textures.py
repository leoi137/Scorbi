"""Floors, walls and rugs for render_items.py: CC0 textures from Poly Haven (1k colour maps, saved as PNG), and carpets made here from noise.

Poly Haven's assets are CC0 (polyhaven.com/license). Its API terms ask for a user agent that names the software: it is set below.
Every eighth floor, by name, is kept for `val`: no training render shows it.
Rerun to resume: files already on disk are skipped.
Usage: get_textures.py <out dir>
"""
import io
import json
import pathlib
import random
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

OUT = pathlib.Path(sys.argv[1])
AGENT = {"User-Agent": "scorbi-item-detector/0.1 (github.com/leoi137/Scorbi)"}
NOT_A_ROOM = {"road", "asphalt", "sand", "gravel", "snow", "rock", "terrain", "aerial", "bark", "natural", "cobblestone"}
WALLS, CARPETS = 60, 24


def get(url: str) -> bytes:
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            error = e
    raise RuntimeError(f"{url}: {error!r}")


def fetch(name: str) -> str:
    path = OUT / f"{name}.png"
    if path.exists():
        return "have"
    files = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
    if "Diffuse" not in files:  # a few have their colour under another name: left out
        return "none"
    Image.open(io.BytesIO(get(files["Diffuse"]["1k"]["jpg"]["url"]))).convert("RGB").resize((1024, 1024)).save(path.with_suffix(".part"), format="PNG")
    path.with_suffix(".part").rename(path)
    return "got"


def carpet(rng: np.random.Generator) -> Image.Image:
    """A plain carpet: one colour, speckled at the size of a tuft and mottled at the size of a hand. 512 px for 0.3 m."""
    base = np.array(rng.choice([(196, 184, 165), (150, 150, 152), (110, 95, 80), (90, 100, 120), (175, 160, 140), (120, 125, 110), (70, 70, 75), (160, 120, 100)]), float)
    base = np.clip(base + rng.normal(0, 14, 3), 20, 235)
    fine = rng.normal(0, rng.uniform(8, 22), (512, 512, 1))
    coarse = np.asarray(Image.fromarray(rng.normal(128, 40, (16, 16)).clip(0, 255).astype(np.uint8)).resize((512, 512), Image.BICUBIC), float)[..., None] - 128
    tint = rng.normal(0, 5, (512, 512, 3))
    return Image.fromarray(np.clip(base + fine + coarse * rng.uniform(0.05, 0.25) + tint, 0, 255).astype(np.uint8))


OUT.mkdir(parents=True, exist_ok=True)
assets = json.loads(get("https://api.polyhaven.com/assets?t=textures"))
floors = sorted(k for k, v in assets.items() if "floor" in v["categories"] and not NOT_A_ROOM & set(v["categories"]))
walls = sorted(k for k, v in assets.items() if {"wall", "plaster", "brick"} & set(v["categories"]) and "floor" not in v["categories"])
rugs = sorted(k for k, v in assets.items() if {"fabric", "carpet", "woven", "leather"} & set(v["categories"]) and k not in floors)
random.Random(0).shuffle(walls)
index = {}
for pool, names in (("floor", floors), ("wall", sorted(walls[:WALLS])), ("rug", rugs)):
    for n, name in enumerate(names):
        size = assets[name].get("dimensions") or [1000, 1000]  # what one tile of the texture covers [mm]
        index[name] = dict(pool=pool, size_m=round(max(size[0], 100) / 1000, 3), split="val" if pool == "floor" and n % 8 == 7 else "train")
rng = np.random.default_rng(0)
for n in range(CARPETS):
    name = f"made_carpet_{n:02d}"
    if not (OUT / f"{name}.png").exists():
        carpet(rng).save(OUT / f"{name}.png")
    else:
        carpet(rng)  # keep the stream of random numbers in step
    index[name] = dict(pool="floor", size_m=0.3, split="val" if n % 8 == 7 else "train", made=True)
names = [k for k, v in index.items() if not v.get("made")]
with ThreadPoolExecutor(6) as ex:
    done = list(ex.map(fetch, names))
for name, result in zip(names, done):
    if result == "none":
        del index[name]
(OUT / "textures.json").write_text(json.dumps(index, indent=1))
count = {(v["pool"], v["split"]): 0 for v in index.values()}
for v in index.values():
    count[v["pool"], v["split"]] += 1
print("TEXTURES COMPLETE", count, {k: done.count(k) for k in set(done)})
