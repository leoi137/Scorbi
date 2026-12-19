"""Show a detector photos from a phone and draw what it finds (research 0139).

    python house_photos.py <det.onnx> <folder of .jpg> <out folder> [--conf 0.3]

Each photo is shown twice: its middle band (full width, three quarters of that in height, the shape of the robot's
picture) and whole. Writes boxes.json (every box at --conf and up, in the pixels of the view) and, in <out>/drawn/,
each view at 832 wide with its boxes, the class and the score. Runs on a CPU with onnxruntime; no GPU, no labels.
The photos themselves are not in the repository.
"""
import argparse
import json
import pathlib
import sys

import cv2
import numpy as np
import onnxruntime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from classes import CLASSES  # noqa: E402
from to_board import boxes_from, shrink  # noqa: E402


def views(picture: np.ndarray) -> dict[str, np.ndarray]:
    h, w = picture.shape[:2]
    band = min(h, round(w * 3 / 4))
    top = (h - band) // 2
    return {"band": picture[top : top + band], "whole": picture}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("onnx")
    parser.add_argument("photos", type=pathlib.Path)
    parser.add_argument("out", type=pathlib.Path)
    parser.add_argument("--conf", type=float, default=0.3)
    args = parser.parse_args()
    (args.out / "drawn").mkdir(parents=True, exist_ok=True)
    session = onnxruntime.InferenceSession(args.onnx, providers=["CPUExecutionProvider"])
    name = session.get_inputs()[0].name
    found = []
    for path in sorted(args.photos.glob("*.jpg")):
        picture = cv2.imread(str(path))  # BGR, as the network was trained
        for view, part in views(picture).items():
            small, ratio = shrink(part)
            rows = boxes_from(session.run(None, {name: small.transpose(2, 0, 1)[None].astype(np.float32)}), args.conf)
            scale = 832 / part.shape[1]
            drawn = cv2.resize(part, (832, round(part.shape[0] * scale)))
            for x0, y0, x1, y1, score, cls in rows:
                box = [float(v) / ratio for v in (x0, y0, x1, y1)]
                found.append(dict(photo=path.stem, view=view, box=[round(v, 1) for v in box], score=round(float(score), 3), cls=CLASSES[int(cls)]))
                a, b = (int(box[0] * scale), int(box[1] * scale)), (int(box[2] * scale), int(box[3] * scale))
                cv2.rectangle(drawn, a, b, (0, 255, 0), 3)
                cv2.putText(drawn, f"{CLASSES[int(cls)]} {score:.2f}", (a[0], max(22, a[1] - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            cv2.imwrite(str(args.out / "drawn" / f"{path.stem}_{view}.jpg"), drawn, [cv2.IMWRITE_JPEG_QUALITY, 85])
    (args.out / "boxes.json").write_text(json.dumps(dict(onnx=args.onnx, conf=args.conf, boxes=found), indent=1))
    for view in ("band", "whole"):
        part = [b for b in found if b["view"] == view]
        by_class = {c: sum(b["cls"] == c for b in part) for c in CLASSES}
        print(f"{view}: {len(part)} boxes on {len(set(b['photo'] for b in part))} photos |", {c: n for c, n in by_class.items() if n})


if __name__ == "__main__":
    main()
