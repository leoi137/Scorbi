"""Show the trained detector a recorded walk-up, and compare where it puts the item with where the stand-in did (research 0137).

`tools/check_approach.py --record_dir` records each walk-up's poses: the body, the joints, the item (a 25 mm block)
and what the robot asked for. This replays them in MuJoCo with the lens camera of `render_items.py`: for each recorded
try a room with walls and a floor from the `val` textures (no training picture has them) and lights drawn as
render_items.py draws them, the item as a block of a colour render_items.py would give one. Every 0.1 s (the stand-in's
10 frames a second) while the item's foot is in the picture, the lens's picture is drawn, put through render_items.py's
camera_work (exposure, blur, noise, JPEG), and shown to the detector.

Three readings of each frame, each as the item's foot ahead of and to the left of the body's origin [m]:

  stand-in   check_approach.py's `look()`: true bearing and true angle under the horizon from the lens's true place,
             the lens taken as level and --lens_height up. `clean` without its errors; `noisy` with them drawn as it
             draws them (tilt up to 1 degree for the try, 0.5 degree of jitter and of bearing a frame); `band` is the
             largest error its noise allows in that frame (tilt and jitter both at their limit, both ways).
  rule       the detector's box read the way the walk-up reads the stand-in: the direction from the box's middle, the
             distance from where its bottom edge's middle meets the floor, the lens taken as level and --lens_height up
  posed      the same box with the lens's true pose (test_detector.py's floor_point): what a robot that knew its own
             tilt and height to the millimetre would read

A frame "has a box" when a box at --conf or more overlaps the item's true box (from the item's pixels, as
render_items.py makes its boxes) by IoU 0.5, of any class. Other boxes at --conf or more are "false boxes".

  MUJOCO_GL=egl PYTHONPATH=<YOLOX> SCORBI_DATA=<data> SCORBI_VAL=val_render.json SCORBI_SIZE=tiny \\
    python replay_walkup.py <textures dir> <yolox_exp.py> <checkpoint.pth> <out dir> <recorded folder>... [--pictures 4]

Writes <out dir>/frames.jsonl (one frame a line), <out dir>/summary.json, and the pictures of the first --pictures
tries of each folder under <out dir>/pictures/<folder>/<episode>/<step>.jpg with their boxes in frames.jsonl.
"""
import argparse
import json
import math
import os
import pathlib
import sys

import mujoco
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from classes import CLASSES  # noqa: E402
from render_items import FOVY, H, LENS, OVER, SEEN, W, Scene, block, camera_work, from_axes  # noqa: E402
from test_detector import iou  # noqa: E402

ITEM = 0.025  # m: check_approach.py's item, drawn as a block
FRAME_EVERY = 5  # control steps: 10 frames a second
DT = 0.02


def quat_wxyz(q, order):
    return q if order == "wxyz" else q[[3, 0, 1, 2]]


def rotate(q, v):
    out = np.zeros(3)
    mujoco.mju_rotVecQuat(out, np.asarray(v, float), np.asarray(q, float))
    return out


def body_frame(p, q, point):
    """`point` (x, y on the floor, world) ahead of and to the left of the body at p, q, as check_approach.py's truth()."""
    f = rotate(q, (1, 0, 0))
    yaw = math.atan2(f[1], f[0])
    rx, ry = point[0] - p[0], point[1] - p[1]
    return np.array([math.cos(yaw) * rx + math.sin(yaw) * ry, -math.sin(yaw) * rx + math.cos(yaw) * ry])


def level_reading(u, v, h_lens):
    """The box's direction and distance read with the lens taken as level and h_lens up, as the walk-up reads the stand-in."""
    f = H / 2 / math.tan(math.radians(FOVY / 2))
    right, down = (u - W / 2) / f, (v - H / 2) / f
    if down <= 1e-6:
        return None
    side = math.atan2(-right, 1.0)
    far = h_lens * math.hypot(1.0, right) / down
    return np.array([LENS[0] + far * math.cos(side), far * math.sin(side)])


def posed_reading(u, v, cam_pos, cam_mat, p, q):
    """The box read with the lens's true pose: where the line of sight through u, v meets the floor, in the body's frame."""
    f = H / 2 / math.tan(math.radians(FOVY / 2))
    ray = cam_mat.reshape(3, 3) @ np.array([(u - W / 2) / f, -(v - H / 2) / f, -1.0])
    if ray[2] > -1e-6:
        return None
    t = cam_pos[2] / -ray[2]
    return body_frame(p, q, cam_pos + t * ray)


def standin(p, q, foot, h_lens, tilt=0.0, jitter=0.0, bearing=0.0):
    """check_approach.py's look() for one robot and one frame, with the given errors [rad]."""
    lens = p + rotate(q, LENS)
    f = rotate(q, (1, 0, 0))
    rel = foot[:2] - lens[:2]
    side = math.atan2(rel[1], rel[0]) - math.atan2(f[1], f[0])
    side = math.atan2(math.sin(side), math.cos(side)) + bearing
    down = math.atan2(lens[2] - foot[2], math.hypot(*rel)) + tilt + jitter
    far = h_lens / math.tan(max(down, 0.03))
    return np.array([LENS[0] + far * math.cos(side), far * math.sin(side)])


def in_view(p, q, foot):
    lens = p + rotate(q, LENS)
    inv = np.array(q, float) * np.array([1, -1, -1, -1])
    v = rotate(inv, foot - lens)
    tx, ty = math.tan(math.radians(62.6 / 2)), math.tan(math.radians(FOVY / 2))
    return v[0] > 0 and abs(v[1]) < v[0] * tx and abs(v[2]) < v[0] * ty, math.hypot(*(foot[:2] - lens[:2]))


class Detector:
    def __init__(self, exp_file, checkpoint):
        import importlib.util

        import torch
        from yolox.data import ValTransform
        from yolox.utils import postprocess

        spec = importlib.util.spec_from_file_location("yolox_exp", exp_file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.exp = module.Exp()
        self.model = self.exp.get_model().eval().cuda()
        self.model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=False)["model"])
        self.torch, self.prep, self.post = torch, ValTransform(legacy=False), postprocess

    def __call__(self, rgb: np.ndarray) -> list[dict]:
        """Boxes as x, y, w, h in the 640 x 480 picture, with score and class; confidence 0.001 and up."""
        bgr = rgb[..., ::-1].copy()
        ratio = min(self.exp.test_size[0] / bgr.shape[0], self.exp.test_size[1] / bgr.shape[1])
        x = self.torch.from_numpy(self.prep(bgr, None, self.exp.test_size)[0][None]).cuda()
        with self.torch.no_grad():
            rows = self.post(self.model(x), self.exp.num_classes, 0.001, self.exp.nmsthre, class_agnostic=False)[0]
        return [dict(bbox=[x0 / ratio, y0 / ratio, (x1 - x0) / ratio, (y1 - y0) / ratio], score=a * b, cls=CLASSES[int(c)])
                for x0, y0, x1, y1, a, b, c in ([] if rows is None else rows.cpu().numpy().tolist())]


def build(rng, textures, index, colour):
    """render_items.py's room for the val split, with its walls set 1.5 to 3 m from the walk-up and nothing else in it, and the item."""
    scene = Scene(rng, textures, index, "val")
    spec = scene.spec
    spec.delete(scene.room)
    walls = sorted(k for k, v in index.items() if v["pool"] == "wall")
    look = scene.wall_look(index, walls)
    back, front, right, left = rng.uniform(1.5, 3.0, 4) + np.array([0.0, 1.2, 0.0, 0.0])
    for (x, y), inward, wide in (((front, (left - right) / 2), (-1, 0, 0), (left + right) / 2), ((-back, (left - right) / 2), (1, 0, 0), (left + right) / 2),
                                 (((front - back) / 2, left), (0, -1, 0), (front + back) / 2), (((front - back) / 2, -right), (0, 1, 0), (front + back) / 2)):
        along = np.cross((0, 0, 1), inward)
        spec.worldbody.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE, size=(wide, 1.25, 1), pos=(x, y, 1.25), quat=from_axes(along, (0, 0, 1)), contype=0, conaffinity=0, **look)
    item = spec.worldbody.add_body(name="item", mocap=True, pos=(0, 0, -1))
    item.add_geom(name="item", type=mujoco.mjtGeom.mjGEOM_BOX, size=(ITEM / 2,) * 3, material=scene.plain(colour, 0.3), contype=0, conaffinity=0)
    m = spec.compile()
    m.vis.headlight.ambient[:], m.vis.headlight.diffuse[:], m.vis.headlight.specular[:] = scene.ambient, 0, 0
    m.vis.quality.shadowsize, m.vis.map.shadowclip, m.vis.quality.offsamples = 4096, 3.0, 4
    m.stat.extent, m.vis.map.znear, m.vis.map.zfar = 1.0, 0.004, 30.0
    m.vis.global_.offwidth, m.vis.global_.offheight = W * OVER, H * OVER
    return scene, m


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("textures", type=pathlib.Path)
    parser.add_argument("exp")
    parser.add_argument("checkpoint")
    parser.add_argument("out", type=pathlib.Path)
    parser.add_argument("folders", nargs="+", type=pathlib.Path)
    parser.add_argument("--lens_height", type=float, default=0.0935)
    parser.add_argument("--conf", type=float, default=0.3)
    parser.add_argument("--pictures", type=int, default=4, help="keep the pictures of this many tries of each folder")
    parser.add_argument("--seed", type=int, default=137)
    args = parser.parse_args()
    index = json.loads((args.textures / "textures.json").read_text())
    detect = Detector(args.exp, args.checkpoint)
    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    with open(args.out / "frames.jsonl", "w") as log:
        for fi, folder in enumerate(args.folders):
            meta_all = json.loads((folder / "episodes.json").read_text())
            meta, episodes = meta_all["meta"], meta_all["episodes"]
            poses = np.load(folder / "poses.npz")
            for e in episodes:
                k = e["episode"]
                rng = np.random.default_rng([args.seed, fi, k])
                colour = block(rng)["parts"][0]["rgb"]
                scene, m = build(rng, args.textures, index, colour)
                d = mujoco.MjData(m)
                renderer = mujoco.Renderer(m, H * OVER, W * OVER)
                cam = m.camera("lens").id
                item_geom, mocap = m.geom("item").id, m.body("item").mocapid[0]
                tilt = rng.uniform(-1, 1) * math.radians(1.0)  # as check_approach.py draws it, for one try
                stop = int(round(e["seconds_to_stop"] / DT)) if e["stopped"] else int(poses["length"][k])
                keep = k < args.pictures
                for t in range(0, stop + 1, FRAME_EVERY):
                    p, q = poses["root_pos"][t, k].astype(float), quat_wxyz(poses["root_quat"][t, k].astype(float), meta["quat_order"])
                    if np.isnan(p).any():
                        break
                    middle = poses["item_pos"][t, k].astype(float)
                    foot = middle - np.array([0.0, 0.0, ITEM / 2])
                    seen, far = in_view(p, q, foot)
                    if not seen:
                        continue
                    d.qpos[:3], d.qpos[3:7], d.qpos[7:] = p, q, poses["joint_pos"][t, k]
                    d.mocap_pos[mocap], d.mocap_quat[mocap] = middle, (1, 0, 0, 0)
                    mujoco.mj_forward(m, d)
                    renderer.disable_segmentation_rendering()
                    renderer.update_scene(d, camera="lens")
                    picture = renderer.render().copy()
                    renderer.enable_segmentation_rendering()
                    renderer.update_scene(d, camera="lens")
                    seg = renderer.render()
                    mine = (seg[..., 0] == item_geom) & (seg[..., 1] == int(mujoco.mjtObj.mjOBJ_GEOM))
                    ys, xs = np.nonzero(mine)
                    truth_box = None
                    if len(xs) >= SEEN * OVER * OVER:
                        truth_box = [xs.min() / OVER, ys.min() / OVER, (xs.max() + 1 - xs.min()) / OVER, (ys.max() + 1 - ys.min()) / OVER]
                    image = camera_work(rng, picture)
                    rgb = np.asarray(image.convert("RGB"))
                    boxes = [b for b in detect(rgb) if b["score"] >= args.conf]
                    match = max(((iou(b["bbox"], truth_box), b) for b in boxes), key=lambda x: x[0], default=(0.0, None)) if truth_box else (0.0, None)
                    hit = match[1] if match[0] >= 0.5 else None
                    truth = body_frame(p, q, foot)
                    clean = standin(p, q, foot, args.lens_height)
                    noisy = standin(p, q, foot, args.lens_height, tilt=tilt, jitter=rng.uniform(-1, 1) * math.radians(0.5), bearing=rng.uniform(-1, 1) * math.radians(0.5))
                    band = [standin(p, q, foot, args.lens_height, tilt=s * math.radians(1.5)) for s in (-1, 1)]
                    row = dict(folder=folder.name, episode=k, robot=e["robot"], step=t, lens_to_item_m=round(far, 4), truth=truth.round(4).tolist(), item_pixels=int(len(xs) / OVER / OVER),
                               truth_box=truth_box, standin_clean=clean.round(4).tolist(), standin_noisy=noisy.round(4).tolist(),
                               standin_band_ahead=[round(float(b[0]), 4) for b in band], boxes=len(boxes), false_boxes=len(boxes) - (hit is not None),
                               hit=None if hit is None else dict(cls=hit["cls"], score=round(hit["score"], 3), iou=round(match[0], 3), bbox=[round(v, 1) for v in hit["bbox"]]))
                    if hit:
                        x, y, w, h = hit["bbox"]
                        rule = level_reading(x + w / 2, y + h, args.lens_height)
                        posed = posed_reading(x + w / 2, y + h, d.cam_xpos[cam].copy(), d.cam_xmat[cam].copy(), p, q)
                        row["rule"] = None if rule is None else rule.round(4).tolist()
                        row["posed"] = None if posed is None else posed.round(4).tolist()
                    if keep:
                        where = args.out / "pictures" / folder.name / str(k)
                        where.mkdir(parents=True, exist_ok=True)
                        image.save(where / f"{t:04d}.jpg", "JPEG", quality=92)
                        row["all_boxes"] = [dict(cls=b["cls"], score=round(b["score"], 3), bbox=[round(v, 1) for v in b["bbox"]]) for b in boxes]
                    log.write(json.dumps(row) + "\n")
                    rows.append(row)
                renderer.close()
                print(f"{folder.name} try {k}: {sum(r['folder'] == folder.name and r['episode'] == k for r in rows)} frames", flush=True)
    summary = summarise(rows, args)
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1))
    print("RESULT", json.dumps(summary))


def summarise(rows, args) -> dict:
    band = lambda d: "0.23 to 0.5 m" if d < 0.5 else "0.5 to 0.8 m" if d < 0.8 else "0.8 to 1.3 m"  # noqa: E731
    pc = lambda v, at: round(float(np.percentile(v, at)), 1) if len(v) else None  # noqa: E731
    out = {"conf": args.conf, "lens_height_taken_m": args.lens_height, "frames": len(rows), "tries": len({(r["folder"], r["episode"]) for r in rows}), "by_folder": {}}
    for folder in sorted({r["folder"] for r in rows}) + ["all"]:
        mine = [r for r in rows if folder == "all" or r["folder"] == folder]
        res = {}
        for b in ("0.23 to 0.5 m", "0.5 to 0.8 m", "0.8 to 1.3 m", "all"):
            fr = [r for r in mine if b == "all" or band(r["lens_to_item_m"]) == b]
            if not fr:
                continue
            hits = [r for r in fr if r["hit"] and r.get("rule")]
            err = lambda key, i: [(r[key][i] - r["truth"][i]) * 1000 for r in hits]  # noqa: E731
            sn = lambda i: [(r["standin_noisy"][i] - r["truth"][i]) * 1000 for r in fr]  # noqa: E731
            inside = [min(r["standin_band_ahead"]) <= r["rule"][0] <= max(r["standin_band_ahead"]) for r in hits]
            dirn = [abs(math.degrees(math.atan2(r["rule"][1], r["rule"][0] - LENS[0]) - math.atan2(r["truth"][1], r["truth"][0] - LENS[0]))) for r in hits]
            res[b] = {
                "frames": len(fr), "item_in_view_with_a_true_box": sum(r["truth_box"] is not None for r in fr),
                "has_a_box": round(len([r for r in fr if r["hit"]]) / len(fr), 4),
                "has_a_box_of_the_true_box": round(len([r for r in fr if r["hit"]]) / max(1, sum(r["truth_box"] is not None for r in fr)), 4),
                "class_block": round(sum(r["hit"]["cls"] == "block" for r in fr if r["hit"]) / max(1, len([r for r in fr if r["hit"]])), 4),
                "false_boxes_a_frame": round(sum(r["false_boxes"] for r in fr) / len(fr), 3),
                "direction_error_deg": {"p50": pc(dirn, 50), "p90": pc(dirn, 90), "share_within_1": round(float(np.mean([x <= 1.0 for x in dirn])), 4) if dirn else None},
                "rule_ahead_error_mm": {"p10": pc(err("rule", 0), 10), "p50": pc(err("rule", 0), 50), "p90": pc(err("rule", 0), 90), "abs_p90": pc(np.abs(err("rule", 0)), 90)},
                "rule_side_error_mm": {"p50": pc(err("rule", 1), 50), "abs_p90": pc(np.abs(err("rule", 1)), 90)},
                "posed_ahead_error_mm": {"p50": pc([(r["posed"][0] - r["truth"][0]) * 1000 for r in hits if r.get("posed")], 50),
                                         "abs_p90": pc(np.abs([(r["posed"][0] - r["truth"][0]) * 1000 for r in hits if r.get("posed")]), 90)},
                "rule_minus_standin_clean_ahead_mm": {"p50": pc([(r["rule"][0] - r["standin_clean"][0]) * 1000 for r in hits], 50)},
                "standin_noisy_ahead_error_mm": {"p10": pc(sn(0), 10), "p50": pc(sn(0), 50), "p90": pc(sn(0), 90), "abs_p90": pc(np.abs(sn(0)), 90)},
                "standin_noisy_side_error_mm": {"abs_p90": pc(np.abs(sn(1)), 90)},
                "rule_ahead_inside_the_standins_band": round(float(np.mean(inside)), 4) if inside else None,
            }
        out["by_folder"][folder] = res
    return out


if __name__ == "__main__":
    main()
