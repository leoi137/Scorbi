"""Does a detector miss an item because it fills too much of the picture? Show it the same photos shrunk (research 0141).

    python shrink_test.py <det.onnx> <folder of .jpg> <items.json> <out folder> [--conf 0.3] [--scales 1,0.7,...]

items.json: {"items": {"1529": [{"name": "A", "cls": "battery", "box": [x0, y0, x1, y1]}, ...]}}, boxes in the photo's
middle band (full width, three quarters of that in height) at 832 x 624.

For each scale the band is reduced with area averaging to 640 x 480 times the scale, put in the top left of a grey
(114) 640 x 480 picture, the robot camera's size, and given to the network as YOLOX gives it any picture. "first" is
the way of house_photos.py: the full-size band straight into YOLOX's fit, which skips most of a large photo's pixels.

An item is found when a box of any class at --conf or more overlaps its box by IoU 0.5. An item's "long side" is the
diagonal of its box in the network's 416-wide picture. Writes results.json and drawn/<photo>_<scale>.jpg. CPU only.
"""
import argparse
import json
import math
import pathlib
import sys

import cv2
import numpy as np
import onnxruntime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from classes import CLASSES  # noqa: E402
from to_board import boxes_from, shrink  # noqa: E402

BINS = (("over 100", 100.0), ("50 to 100", 50.0), ("25 to 50", 25.0), ("12 to 25", 12.0), ("under 12", 0.0))


def overlap(a, b) -> float:
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    both = max(0.0, w) * max(0.0, h)
    return both / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - both)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("onnx")
    parser.add_argument("photos", type=pathlib.Path)
    parser.add_argument("items")
    parser.add_argument("out", type=pathlib.Path)
    parser.add_argument("--conf", type=float, default=0.3)
    parser.add_argument("--scales", default="1,0.7,0.5,0.35,0.25,0.18,0.125")
    args = parser.parse_args()
    (args.out / "drawn").mkdir(parents=True, exist_ok=True)
    session = onnxruntime.InferenceSession(args.onnx, providers=["CPUExecutionProvider"])
    name = session.get_inputs()[0].name
    items = json.load(open(args.items))["items"]
    rows, others = [], {}
    for photo, its in sorted(items.items()):
        picture = cv2.imread(str(args.photos / f"IMG_{photo}.jpg"))
        h, w = picture.shape[:2]
        band = min(h, round(w * 3 / 4))
        band = picture[(h - band) // 2 : (h - band) // 2 + band]
        for scale in ["first"] + [float(s) for s in args.scales.split(",")]:
            if scale == "first":
                shown, s, to_shown = band, 1.0, band.shape[1] / 832
            else:
                s, to_shown = scale, 640 / 832 * scale
                small = cv2.resize(band, (round(640 * s), round(480 * s)), interpolation=cv2.INTER_AREA)
                shown = np.full((480, 640, 3), 114, np.uint8)
                shown[: small.shape[0], : small.shape[1]] = small
            fitted, ratio = shrink(shown)
            found = boxes_from(session.run(None, {name: fitted.transpose(2, 0, 1)[None].astype(np.float32)}), args.conf)
            found = [([float(v) / ratio for v in r[:4]], float(r[4]), CLASSES[int(r[5])]) for r in found]
            used = set()
            draw_scale = 640 / shown.shape[1]
            drawn = cv2.resize(shown, (640, 480)) if scale == "first" else shown.copy()
            for it in its:
                box = [v * to_shown for v in it["box"]]
                best = max(((overlap(box, b), k) for k, (b, _, _) in enumerate(found)), default=(0.0, -1))
                hit = best[0] >= 0.5
                if hit:
                    used.add(best[1])
                long_side = math.hypot(box[2] - box[0], box[3] - box[1]) * ratio
                rows.append(dict(photo=photo, item=it["name"], cls=it["cls"], scale=scale, long_side_px=round(long_side, 1), found=hit,
                                 called=found[best[1]][2] if hit else None, score=round(found[best[1]][1], 3) if hit else None, iou=round(best[0], 2)))
                cv2.rectangle(drawn, (int(box[0] * draw_scale), int(box[1] * draw_scale)), (int(box[2] * draw_scale), int(box[3] * draw_scale)), (255, 128, 0), 1)
            others[f"{photo}_{scale}"] = len(found) - len(used)
            for b, score, cls in found:
                a, c = (int(b[0] * draw_scale), int(b[1] * draw_scale)), (int(b[2] * draw_scale), int(b[3] * draw_scale))
                cv2.rectangle(drawn, a, c, (0, 255, 0), 2)
                cv2.putText(drawn, f"{cls} {score:.2f}", (a[0], max(14, a[1] - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.imwrite(str(args.out / "drawn" / f"{photo}_{scale}.jpg"), drawn, [cv2.IMWRITE_JPEG_QUALITY, 88])
    (args.out / "results.json").write_text(json.dumps(dict(onnx=args.onnx, conf=args.conf, rows=rows, other_boxes=others), indent=1))
    kinds = sorted(set(r["cls"] for r in rows))
    print("found of shown, by scale (\"first\" is house_photos.py's way):")
    for scale in ["first"] + [float(s) for s in args.scales.split(",")]:
        part = [r for r in rows if r["scale"] == scale]
        print(f"  {scale}: " + " | ".join(f"{k} {sum(r['found'] for r in part if r['cls'] == k)}/{sum(r['cls'] == k for r in part)}" for k in kinds)
              + f" | other boxes {sum(v for key, v in others.items() if key.endswith('_' + str(scale)))}"
              + " | called: " + str(sorted(set(r["called"] for r in part if r["found"]))))
    print("found of shown, by long side in the network's picture (every scale but \"first\"):")
    for label, low in BINS:
        high = {100.0: 1e9, 50.0: 100.0, 25.0: 50.0, 12.0: 25.0, 0.0: 12.0}[low]
        part = [r for r in rows if r["scale"] != "first" and low <= r["long_side_px"] < high]
        print(f"  {label} px: " + " | ".join(f"{k} {sum(r['found'] for r in part if r['cls'] == k)}/{sum(r['cls'] == k for r in part)}" for k in kinds))
    for r in rows:
        if r["cls"] == "battery" and r["found"]:
            print(f"  battery found: {r['photo']} {r['item']} scale {r['scale']} long {r['long_side_px']} px as {r['called']} {r['score']} (IoU {r['iou']})")


if __name__ == "__main__":
    main()
