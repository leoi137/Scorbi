"""Why a detector misses rendered items and what its false boxes are. Reads make_coco.py's val_render.json and the boxes test_detector.py saved.

For every item: found (same class, IoU 0.5 or more), or else the best box on it of any class: "other class" (IoU 0.5 or more, wrong class),
"loose" (same class, IoU 0.3 to 0.5), or "nothing". For every false box: "other class" (IoU 0.5 or more with an item of another class),
"loose" (IoU 0.3 to 0.5 with an item of its class), "twice" (on an item a better box already found), or "on nothing".

Usage: why_missed.py <val_render.json> <boxes.json> [--conf 0.3]
"""
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from classes import CLASSES  # noqa: E402
from test_detector import iou  # noqa: E402

truth, boxes = json.loads(open(sys.argv[1]).read()), json.loads(open(sys.argv[2]).read())
conf = float(sys.argv[sys.argv.index("--conf") + 1]) if "--conf" in sys.argv else 0.3
items, kept = collections.defaultdict(list), collections.defaultdict(list)
for a in truth["annotations"]:
    items[a["image_id"]].append(a)
for b in boxes:
    if b["score"] >= conf:
        kept[b["image_id"]].append(b)

fate, false, mixed = collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter()
size = lambda a: "under 100 px" if a["pixels"] < 100 else "100 to 400 px" if a["pixels"] < 400 else "400 to 1,600 px" if a["pixels"] < 1600 else "over 1,600 px"  # noqa: E731
for im in truth["images"]:
    mine, used = items[im["id"]], set()
    for b in sorted(kept[im["id"]], key=lambda b: -b["score"]):
        overlaps = [(iou(b["bbox"], a["bbox"]), k) for k, a in enumerate(mine)]
        same = max(((o, k) for o, k in overlaps if mine[k]["category_id"] == b["category_id"] and k not in used), default=(0, None))
        if same[0] >= 0.5:
            used.add(same[1])
            continue
        best = max(overlaps, default=(0, None))
        if best[0] >= 0.5 and mine[best[1]]["category_id"] != b["category_id"]:
            false["other class"] += 1
            mixed[CLASSES[mine[best[1]]["category_id"] - 1], CLASSES[b["category_id"] - 1]] += 1
        elif best[0] >= 0.5:
            false["twice"] += 1
        elif any(0.3 <= o < 0.5 and mine[k]["category_id"] == b["category_id"] for o, k in overlaps):
            false["loose"] += 1
        else:
            false["on nothing: " + CLASSES[b["category_id"] - 1]] += 1
    for k, a in enumerate(mine):
        if k in used:
            what = "found"
        else:
            over = [(iou(b["bbox"], a["bbox"]), b["category_id"] == a["category_id"]) for b in kept[im["id"]]]
            what = "other class" if any(o >= 0.5 and not s for o, s in over) else "loose" if any(0.3 <= o < 0.5 and s for o, s in over) else "nothing"
        for key in (("all", ""), ("class", CLASSES[a["category_id"] - 1]), ("kind", a["kind"]), ("cut by the edge", str(a["cut"])), ("stood on end", str(a["stood"])), ("size", size(a)),
                    ("near, under 0.5 m, cut", str(a["cut"])) if a["distance_m"] < 0.5 else ("far", "")):
            fate[key][what] += 1

for key in sorted(fate):
    if key[0] == "far":
        continue
    c = fate[key]
    n = sum(c.values())
    print(f"{key[0]:24s} {key[1]:16s} {n:5d}  found {c['found'] / n:5.1%}  other class {c['other class'] / n:5.1%}  loose {c['loose'] / n:5.1%}  nothing {c['nothing'] / n:5.1%}")
print("false boxes a picture:", {k: round(v / len(truth["images"]), 3) for k, v in false.most_common()})
print("taken for another class (is, called):", mixed.most_common(8))
