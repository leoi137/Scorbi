"""How wrong the distance read off a box gets when the lens's tilt or height is not known exactly.

test_detector.py reads the distance with the true tilt and height of each render. On the robot they come from the motion sensor and the
leg angles, with errors. This repeats the reading on the same found boxes with the tilt off by a fixed angle (nose down is positive) or
the height off by a fixed amount, and prints the middle error in percent by distance.

Usage: tilt_matters.py <val_render.json> <boxes.json> [--conf 0.3]
"""
import collections
import json
import math
import pathlib
import statistics
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from test_detector import FOVY, iou  # noqa: E402

truth, boxes = json.loads(open(sys.argv[1]).read()), json.loads(open(sys.argv[2]).read())
conf = float(sys.argv[sys.argv.index("--conf") + 1]) if "--conf" in sys.argv else 0.3
kept = collections.defaultdict(list)
for b in boxes:
    if b["score"] >= conf:
        kept[b["image_id"]].append(b)
images = {im["id"]: im for im in truth["images"]}
pairs = []  # (picture, item, the box that found it)
for a in truth["annotations"]:
    if a.get("cut"):
        continue
    best = max(((iou(b["bbox"], a["bbox"]), k) for k, b in enumerate(kept[a["image_id"]]) if b["category_id"] == a["category_id"]), default=(0, None))
    if best[0] >= 0.5:
        pairs.append((images[a["image_id"]], a, kept[a["image_id"]][best[1]]))


def distance(im, box, tilt_deg=0.0, height_m=0.0):
    x, y, w, h = box["bbox"]
    f = im["height"] / 2 / math.tan(math.radians(FOVY / 2))
    ray = np.array([(x + w / 2 - im["width"] / 2) / f, -(y + h - im["height"] / 2) / f, -1.0])
    t = math.radians(tilt_deg)  # the camera believed turned about its own right-hand axis
    ray = np.array(im["lens_axes"]).reshape(3, 3) @ (np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]) @ ray)
    if ray[2] > -1e-6:
        return None
    return math.hypot(ray[0], ray[1]) * (im["lens_height_m"] + height_m) / -ray[2]


band = lambda d: "0 to 0.5 m" if d < 0.5 else "0.5 to 1.0 m" if d < 1.0 else "1.0 to 1.5 m"  # noqa: E731
print(len(pairs), "found items, not cut by the edge")
for label, kw in (("known exactly", {}), ("tilt off 1 degree", dict(tilt_deg=1.0)), ("tilt off -1 degree", dict(tilt_deg=-1.0)), ("tilt off 2 degrees", dict(tilt_deg=2.0)),
                  ("height off +5 mm", dict(height_m=0.005)), ("height off +10 mm", dict(height_m=0.010))):
    errors, lost = collections.defaultdict(list), 0
    for im, a, b in pairs:
        if a["distance_m"] >= 1.5:
            continue
        d = distance(im, b, **kw)
        if d is None:
            lost += 1
            continue
        errors[band(a["distance_m"])].append(abs(d - a["distance_m"]) / a["distance_m"] * 100)
    print(f"{label:20s}", {k: f"{statistics.median(v):.1f}% ({len(v)})" for k, v in sorted(errors.items())}, "no floor point:", lost)
