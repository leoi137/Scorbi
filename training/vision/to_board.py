"""The detector as the board would run it: one fixed picture size, raw outputs, 8-bit numbers.

  export  (the training venv)   a checkpoint to ONNX at 416 wide by 320 high, the camera's 4:3. The network ends at its six raw
                                outputs, a pair for each of three grids: where the box is (4 numbers) and what it is (1 + 10
                                numbers between 0 and 1). Boxes and scores keep outputs of their own because 8-bit numbers
                                share one scale an output: together, the scores would get the boxes' coarse steps.
  calib   (either venv)         300 training pictures, shrunk as the detector reads them, for Rockchip's converter to set its scales by.
  run     (the converter's venv) run the ONNX file with onnxruntime (floats) or as Rockchip's rknn-toolkit2 builds it for the
                                RK3566 with 8-bit numbers, in the toolkit's simulator on this machine, over a val file. Writes boxes
                                that test_detector.py --boxes scores, so floats and 8-bit go through the same steps after the network.

What this does not say: how fast it runs on the board, or which layers the board's chip runs itself. The simulator answers neither.

Usage:
  python to_board.py export <yolox_exp.py> <checkpoint.pth> <out.onnx>          env as for yolox_exp.py
  python to_board.py calib <data dir> <out dir>
  python to_board.py run <model.onnx> <data dir> <val_render.json> <boxes.json> [--rknn <calib dir> [--save model.rknn]
                         [--algorithm normal|kl_divergence|mmse] [--no-8-bit] [--analyse <dir>]]
  --no-8-bit builds for the board without rounding to 8 bits: the control that says whether a loss comes from the rounding or from a mistake here.
"""
import json
import pathlib
import random
import sys

import numpy as np

HEIGHT, WIDTH = 320, 416
STRIDES = (8, 16, 32)
NMS = 0.65  # YOLOX's own


def shrink(picture: np.ndarray):
    """As YOLOX's ValTransform does: fit inside WIDTH x HEIGHT from the top left, grey (114) for the rest. BGR, 0 to 255."""
    import cv2

    ratio = min(HEIGHT / picture.shape[0], WIDTH / picture.shape[1])
    small = cv2.resize(picture, (int(picture.shape[1] * ratio), int(picture.shape[0] * ratio)), interpolation=cv2.INTER_LINEAR)
    out = np.full((HEIGHT, WIDTH, 3), 114, np.uint8)
    out[: small.shape[0], : small.shape[1]] = small
    return out, ratio


def boxes_from(outputs: list[np.ndarray], conf: float = 0.001) -> np.ndarray:
    """The six raw outputs of one picture to rows of x0, y0, x1, y1, score, class, as YOLOX's own decode and postprocess do."""
    rows = []
    for k, stride in enumerate(STRIDES):
        place, what = outputs[2 * k][0], outputs[2 * k + 1][0]  # (4, h, w), (11, h, w)
        h, w = place.shape[1:]
        gy, gx = np.mgrid[:h, :w]
        cx, cy, bw, bh = (place[0] + gx) * stride, (place[1] + gy) * stride, np.exp(place[2]) * stride, np.exp(place[3]) * stride
        cls = what[1:].argmax(0)
        score = what[0] * what[1:].max(0)
        rows.append(np.stack([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2, score, cls], -1).reshape(-1, 6))
    rows = np.concatenate(rows)
    rows = rows[rows[:, 4] >= conf]
    keep = []
    for c in np.unique(rows[:, 5]):  # for each class, the best box, then the best that does not overlap a kept one by more than NMS
        part = rows[rows[:, 5] == c]
        part = part[np.argsort(-part[:, 4])]
        area = (part[:, 2] - part[:, 0]) * (part[:, 3] - part[:, 1])
        alive = np.ones(len(part), bool)
        for i in range(len(part)):
            if not alive[i]:
                continue
            keep.append(part[i])
            x0, y0 = np.maximum(part[i, 0], part[i + 1:, 0]), np.maximum(part[i, 1], part[i + 1:, 1])
            x1, y1 = np.minimum(part[i, 2], part[i + 1:, 2]), np.minimum(part[i, 3], part[i + 1:, 3])
            inter = np.clip(x1 - x0, 0, None) * np.clip(y1 - y0, 0, None)
            alive[i + 1:] &= inter / (area[i] + area[i + 1:] - inter + 1e-9) <= NMS
    return np.array(keep).reshape(-1, 6)


def export(exp_file: str, checkpoint: str, out: str) -> None:
    import torch
    from torch import nn
    from yolox.exp import get_exp
    from yolox.models.network_blocks import SiLU
    from yolox.utils import replace_module

    class Raw(nn.Module):
        def __init__(self, model):
            super().__init__()
            self.backbone, self.head = model.backbone, model.head

        def forward(self, x):
            head, outputs = self.head, []
            for k, feature in enumerate(self.backbone(x)):
                feature = head.stems[k](feature)
                reg = head.reg_convs[k](feature)
                outputs += [head.reg_preds[k](reg), torch.cat([head.obj_preds[k](reg), head.cls_preds[k](head.cls_convs[k](feature))], 1).sigmoid()]
            return tuple(outputs)

    exp = get_exp(exp_file, None)
    model = exp.get_model()
    model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=False)["model"])
    model = replace_module(model.eval(), nn.SiLU, SiLU)  # x * sigmoid(x), written out: every converter knows it
    names = [f"{kind}{stride}" for stride in STRIDES for kind in ("place", "what")]
    torch.onnx.export(Raw(model).eval(), torch.zeros(1, 3, HEIGHT, WIDTH), out, input_names=["picture"], output_names=names, opset_version=12, dynamo=False)
    print("EXPORTED", out, sum(p.numel() for p in model.parameters()), "weights")


def calib(data: pathlib.Path, out: pathlib.Path, count: int = 300) -> None:
    import cv2

    out.mkdir(parents=True, exist_ok=True)
    images = json.loads((data / "annotations" / "train_all.json").read_text())["images"]
    random.Random(0).shuffle(images)
    renders, photos = [im for im in images if im["src"] == "render"], [im for im in images if im["src"] != "render"]
    names = []
    for n, im in enumerate(renders[: count * 2 // 3] + photos[: count - count * 2 // 3]):  # two renders for each photo: the board sees the floor, not a street
        cv2.imwrite(str(out / f"{n:04d}.png"), shrink(cv2.imread(str(data / im["file_name"])))[0])
        names.append(str((out / f"{n:04d}.png").resolve()))
    (out / "list.txt").write_text("\n".join(names) + "\n")
    print("CALIB", len(names), "pictures")


def run(onnx: str, data: pathlib.Path, val: str, out: str, calib_dir: str | None, save: str | None, algorithm: str = "normal", quantize: bool = True, analyse: str | None = None) -> None:
    import cv2

    images = json.loads((data / "annotations" / val).read_text())["images"]
    if calib_dir:
        from rknn.api import RKNN

        rknn = RKNN(verbose=False)
        # the pictures are fed as they are (BGR, 0 to 255); the converter reads its own pictures as RGB, so it is told to swap them
        rknn.config(mean_values=[[0, 0, 0]], std_values=[[1, 1, 1]], quant_img_RGB2BGR=True, target_platform="rk3566", quantized_algorithm=algorithm)
        assert rknn.load_onnx(model=onnx) == 0
        assert rknn.build(do_quantization=quantize, dataset=str(pathlib.Path(calib_dir) / "list.txt")) == 0
        if analyse:  # layer by layer, how far the 8-bit network is from the float one on one calibration picture
            first = (pathlib.Path(calib_dir) / "list.txt").read_text().split()[0]
            rknn.accuracy_analysis(inputs=[first], output_dir=analyse)
        if save:
            assert rknn.export_rknn(save) == 0
        assert rknn.init_runtime() == 0  # no target: the simulator
        network = lambda picture: rknn.inference(inputs=[picture[None]], data_format="nhwc")  # noqa: E731
    else:
        import onnxruntime

        session = onnxruntime.InferenceSession(onnx, providers=["CPUExecutionProvider"])
        network = lambda picture: session.run(None, {"picture": picture.transpose(2, 0, 1)[None].astype(np.float32)})  # noqa: E731
    boxes = []
    for n, im in enumerate(images, 1):
        picture, ratio = shrink(cv2.imread(str(data / im["file_name"])))
        for x0, y0, x1, y1, score, cls in boxes_from([np.asarray(o, np.float32) for o in network(picture)]).tolist():
            boxes.append(dict(image_id=im["id"], category_id=int(cls) + 1, bbox=[x0 / ratio, y0 / ratio, (x1 - x0) / ratio, (y1 - y0) / ratio], score=score))
        if n % 250 == 0:
            print(n, "of", len(images), flush=True)
    pathlib.Path(out).write_text(json.dumps(boxes))
    print("BOXES COMPLETE", len(boxes), (f"8-bit ({algorithm}), RK3566 simulator" if quantize else "not 8-bit, RK3566 simulator") if calib_dir else "floats, onnxruntime", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "export":
        export(*sys.argv[2:5])
    elif sys.argv[1] == "calib":
        calib(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))
    else:
        flag = lambda name: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None  # noqa: E731
        run(sys.argv[2], pathlib.Path(sys.argv[3]), sys.argv[4], sys.argv[5], flag("--rknn"), flag("--save"), flag("--algorithm") or "normal", "--no-8-bit" not in sys.argv, flag("--analyse"))
