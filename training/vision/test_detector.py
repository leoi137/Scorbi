"""Score a detector on one of make_coco.py's val files.

Prints, and writes as JSON: AP50 for each class and their mean (pycocotools); at confidence --conf, the share of items found
(by class, and for renders by distance), the false boxes per picture, and for renders how well a box gives the item's place
on the floor: its direction from the box's middle, its distance from where the box's bottom edge meets the floor, with the
lens's height and tilt taken as known (on the robot they come from the leg angles and the motion sensor).

A box is "found" when a box of the same class overlaps it by half or more (IoU 0.5). A "false box" is one that finds nothing.

Usage (env as for yolox_exp.py; SCORBI_VAL picks the file and the test size):
  python test_detector.py <yolox_exp.py> <checkpoint.pth> <out.json>
  python test_detector.py <yolox_exp.py> --boxes <boxes.json> <out.json>     boxes made elsewhere (the 8-bit network), same format as --save
"""
import argparse
import collections
import json
import math
import os
import pathlib
import statistics
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from classes import CLASSES  # noqa: E402

FOVY = 49.0


def predict(exp, checkpoint: str, images: list[dict], batch: int = 64) -> list[dict]:
    import cv2
    import torch
    from yolox.data import ValTransform
    from yolox.utils import postprocess

    model = exp.get_model().eval().cuda()
    model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=False)["model"])
    prep, out = ValTransform(legacy=False), []
    for k in range(0, len(images), batch):
        part, tensors, ratios = images[k:k + batch], [], []
        for im in part:
            picture = cv2.imread(os.path.join(exp.data_dir, im["file_name"]))
            ratios.append(min(exp.test_size[0] / picture.shape[0], exp.test_size[1] / picture.shape[1]))
            tensors.append(prep(picture, None, exp.test_size)[0])
        with torch.no_grad():
            found = postprocess(model(torch.from_numpy(np.stack(tensors)).cuda()), exp.num_classes, 0.001, exp.nmsthre, class_agnostic=False)
        for im, ratio, rows in zip(part, ratios, found):
            for x0, y0, x1, y1, a, b, c in ([] if rows is None else rows.cpu().numpy().tolist()):
                out.append(dict(image_id=im["id"], category_id=int(c) + 1, bbox=[x0 / ratio, y0 / ratio, (x1 - x0) / ratio, (y1 - y0) / ratio], score=a * b))
    return out


def iou(a, b) -> float:
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    return inter / (a[2] * a[3] + b[2] * b[3] - inter + 1e-9)


def floor_point(im: dict, u: float, v: float):
    """Where the line of sight through pixel u, v meets the floor: metres ahead and to the left of the point under the lens. None if it never does."""
    f = im["height"] / 2 / math.tan(math.radians(FOVY / 2))
    ray = np.array(im["lens_axes"]).reshape(3, 3) @ np.array([(u - im["width"] / 2) / f, -(v - im["height"] / 2) / f, -1.0])
    if ray[2] > -1e-6:
        return None
    t = im["lens_height_m"] / -ray[2]
    return t * ray[0], t * ray[1]


def middle(values):
    return round(statistics.median(values), 4) if values else None


def score(truth: dict, boxes: list[dict], conf: float) -> dict:
    from pycocotools.coco import COCO
    from pycocotools.cocoeval import COCOeval

    result = dict(images=len(truth["images"]), items=sum(not a["iscrowd"] for a in truth["annotations"]))
    present = sorted({a["category_id"] for a in truth["annotations"] if not a["iscrowd"]})
    if boxes and present:
        gt = COCO()
        gt.dataset = truth
        gt.createIndex()
        e = COCOeval(gt, gt.loadRes(boxes), "bbox")
        e.evaluate(); e.accumulate()  # noqa: E702
        ap = {}
        for k, c in enumerate(e.params.catIds):
            p = e.eval["precision"][0, :, k, 0, 2]  # IoU 0.5, every size, up to 100 boxes a picture
            if c in present:
                ap[CLASSES[c - 1]] = round(float(p[p > -1].mean()), 4) if (p > -1).any() else 0.0
        result.update(ap50=ap, ap50_mean=round(sum(ap.values()) / len(ap), 4))

    by_image, images = collections.defaultdict(list), {im["id"]: im for im in truth["images"]}
    for a in truth["annotations"]:
        by_image[a["image_id"]].append(a)
    kept = collections.defaultdict(list)
    for b in boxes:
        if b["score"] >= conf:
            kept[b["image_id"]].append(b)
    found, total, false, bands, total_bands = collections.Counter(), collections.Counter(), 0, collections.Counter(), collections.Counter()
    turn, far, far_signed = [], collections.defaultdict(list), []
    band = lambda d: "0 to 0.5 m" if d < 0.5 else "0.5 to 1.0 m" if d < 1.0 else "1.0 to 1.5 m" if d < 1.5 else "over 1.5 m"  # noqa: E731
    for image_id, im in images.items():
        items, used = by_image[image_id], set()
        for b in sorted(kept[image_id], key=lambda b: -b["score"]):
            best = max(((iou(b["bbox"], a["bbox"]), k) for k, a in enumerate(items) if a["category_id"] == b["category_id"] and (k not in used or a["iscrowd"])), default=(0, None))
            if best[0] < 0.5:
                false += 1
                continue
            a = items[best[1]]
            if a["iscrowd"]:
                continue
            used.add(best[1])
            if "distance_m" in a and "lens_axes" in im:
                x, y, w, h = b["bbox"]
                centre, foot = floor_point(im, x + w / 2, y + h / 2), floor_point(im, x + w / 2, y + h)
                if centre:
                    turn.append(abs(math.degrees(math.atan2(centre[1], centre[0])) - a["direction_deg"]))
                if foot and not a.get("cut"):
                    error = (math.hypot(*foot) - a["distance_m"]) / a["distance_m"]
                    far[band(a["distance_m"])].append(abs(error) * 100)
                    far_signed.append(error * 100)
        for k, a in enumerate(items):
            if a["iscrowd"]:
                continue
            name = CLASSES[a["category_id"] - 1]
            total[name] += 1
            found[name] += k in used
            if "distance_m" in a:
                total_bands[name, band(a["distance_m"])] += 1
                bands[name, band(a["distance_m"])] += k in used
    result.update(confidence=conf, found={c: round(found[c] / total[c], 4) for c in total}, found_all=round(sum(found.values()) / max(1, sum(total.values())), 4),
                  false_boxes_per_picture=round(false / len(images), 4))
    if total_bands:
        result["found_by_distance"] = {c: {b: [round(bands[c, b] / n, 4), n] for (cc, b), n in sorted(total_bands.items()) if cc == c} for c in sorted({c for c, _ in total_bands})}
        result["direction_error_deg_middle"] = middle(turn)
        result["distance_error_percent_middle"] = {b: [middle(v), len(v)] for b, v in sorted(far.items())}
        result["distance_error_percent_signed_middle"] = middle(far_signed)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("exp")
    parser.add_argument("checkpoint", nargs="?")
    parser.add_argument("out")
    parser.add_argument("--boxes")
    parser.add_argument("--save")
    parser.add_argument("--conf", type=float, default=0.3)
    args = parser.parse_args()
    from yolox.exp import get_exp

    exp = get_exp(args.exp, None)
    truth = json.loads((pathlib.Path(exp.data_dir) / "annotations" / exp.val_ann).read_text())
    boxes = json.loads(pathlib.Path(args.boxes).read_text()) if args.boxes else predict(exp, args.checkpoint, truth["images"])
    if args.save:
        pathlib.Path(args.save).write_text(json.dumps(boxes))
    result = dict(val=exp.val_ann, test_size=list(exp.test_size), checkpoint=args.checkpoint or args.boxes, **score(truth, boxes, args.conf))
    pathlib.Path(args.out).write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
