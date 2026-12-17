"""The photos and the renders as COCO files, which YOLOX reads.

Reads <data>/manifest.jsonl (build_photos.py) and <data>/renders/{train,val}.jsonl (render_items.py). Writes to <data>/annotations/:
  train_all.json     nine photos in ten, and the training renders
  train_photos.json  the same photos alone
  val_photo.json     the tenth photo (by a hash of its id): no run trains on these
  val_render.json    renders on floors no training render has
Open Images marks some boxes as a group of things ("IsGroupOf"): left out of training, marked `iscrowd` in val so they neither count nor cost.
Usage: make_coco.py <data dir>
"""
import hashlib
import json
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from classes import CLASSES  # noqa: E402

D = pathlib.Path(sys.argv[1])


def size(m: dict) -> dict:
    if "w" not in m:
        with Image.open(D / "images" / m["src"] / f"{m['id']}.jpg") as im:
            m["w"], m["h"] = im.size
    return m


def coco(rows: list[dict], train: bool) -> dict:
    images, boxes = [], []
    for m in rows:
        file = f"renders/images/{m['id']}.jpg" if m["src"] == "render" else f"images/{m['src']}/{m['id']}.jpg"
        images.append(dict(id=len(images) + 1, file_name=file, width=m["w"], height=m["h"], src=m["src"], **{k: m[k] for k in ("lens_height_m", "lens_down_deg", "lean_deg", "lens_axes", "floor") if k in m}))
        for b in m["boxes"]:
            if b.get("group") and train:
                continue
            x0, y0, x1, y1 = b["box"]
            x, y, w, h = x0 * m["w"], y0 * m["h"], (x1 - x0) * m["w"], (y1 - y0) * m["h"]
            if w < 1 or h < 1:
                continue
            boxes.append(dict(id=len(boxes) + 1, image_id=len(images), category_id=CLASSES.index(b["cls"]) + 1, bbox=[round(v, 2) for v in (x, y, w, h)], area=round(w * h, 2),
                              iscrowd=int(bool(b.get("group"))), **{k: b[k] for k in ("kind", "stood", "cut", "pixels", "distance_m", "direction_deg", "radius_m") if k in b}))
    return dict(images=images, annotations=boxes, categories=[dict(id=k + 1, name=c) for k, c in enumerate(CLASSES)])


photos = [json.loads(line) for line in (D / "manifest.jsonl").open()]
with ThreadPoolExecutor(16) as ex:
    photos = list(ex.map(size, photos))
held = lambda m: int(hashlib.md5(f"{m['src']}/{m['id']}".encode()).hexdigest(), 16) % 10 == 0  # noqa: E731
renders = {s: [json.loads(line) for line in (D / "renders" / f"{s}.jsonl").open()] for s in ("train", "val")}
(D / "annotations").mkdir(exist_ok=True)
for name, rows, train in (("train_all", [m for m in photos if not held(m)] + renders["train"], True), ("train_photos", [m for m in photos if not held(m)], True),
                          ("val_photo", [m for m in photos if held(m)], False), ("val_render", renders["val"], False)):
    out = coco(rows, train)
    (D / "annotations" / f"{name}.json").write_text(json.dumps(out))
    count = {c: sum(a["category_id"] == k + 1 for a in out["annotations"]) for k, c in enumerate(CLASSES)}
    print(f"{name}: {len(out['images'])} images, {len(out['annotations'])} boxes", count)
print("COCO COMPLETE")
