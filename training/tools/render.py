#!/usr/bin/env python3
"""Render a recorded episode by playback: the robot is placed in each saved pose. No physics runs.

    MUJOCO_GL=egl python training/tools/render.py <eval folder> --episode 3 --camera pet --out clip.mp4

A folder that also holds ground.npz (check_terrain.py --record_dir) is a walk on ground that is not flat:
its poses are in world coordinates and the ground within --ground_margin of the walk is drawn under them.

Needs mujoco, numpy and ffmpeg. Works on a machine with no GPU.
"""
import argparse
import math
import json
import pathlib
import subprocess

import mujoco
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
CREAM = (1.0, 0.957, 0.878)  # #FFF4E0, the floor and sky of the sim world (Account 1 strategy, part 4)
# The world's look: floor, grid line, sky, and how much the floor glows by itself. The robot's colours are the model's.
# "isaaclab" is the look of NVIDIA's Isaac Lab pictures the owner picked (6 December 2026): pale grey stone slabs
# with thin seams, a pale sky and a clear sun shadow. The values are matched by eye to those pictures.
LOOKS = {
    "cream": {"floor": CREAM, "line": (0.86, 0.80, 0.70), "sky": CREAM, "emission": 0.155, "key": 0.30, "fill": 0.14},
    "isaaclab": {"floor": (0.66, 0.67, 0.69), "line": (0.47, 0.48, 0.51), "sky": (0.85, 0.85, 0.86), "emission": 0.0, "key": 0.62, "fill": 0.12},
}


def recorded_ground(folder: pathlib.Path, path_xy: np.ndarray, margin: float) -> dict | None:
    """The recorded ground within `margin` of the walk, as MuJoCo takes a height field; None for a flat floor.

    Everything is moved so the walk starts at x = y = 0 (`shift`): the shadow is only drawn near the world's origin.
    """
    if not (folder / "ground.npz").exists():
        return None
    g = np.load(folder / "ground.npz")
    h, start, cell = g["heights"], (float(g["x0"]), float(g["y0"])), float(g["cell"])  # h[i, j] at x0 + i * cell, y0 + j * cell
    lo = [max(int((path_xy[:, k].min() - margin - start[k]) / cell), 0) for k in (0, 1)]
    hi = [min(int((path_xy[:, k].max() + margin - start[k]) / cell) + 1, h.shape[k] - 1) for k in (0, 1)]
    part = h[lo[0] : hi[0] + 1, lo[1] : hi[1] + 1]
    low, rise = float(part.min()), max(float(part.max() - part.min()), 1e-3)

    shift = path_xy[0].copy()

    def at(x: float, y: float) -> float:
        i, j = (min(max(int(round((v + shift[k] - start[k]) / cell)), 0), h.shape[k] - 1) for k, v in ((0, x), (1, y)))
        return float(h[i, j])

    return {"heights": ((part - low) / rise).T.astype(np.float32),  # MuJoCo's rows run along y, from 0 to 1
            "half": [(hi[k] - lo[k]) * cell / 2 for k in (0, 1)], "rise": rise,
            "pos": [start[0] + (lo[0] + hi[0]) / 2 * cell - shift[0], start[1] + (lo[1] + hi[1]) / 2 * cell - shift[1], low], "at": at, "shift": shift}


def studio(ball: dict | None = None, look: str = "cream", ground: dict | None = None, item: dict | None = None) -> mujoco.MjModel:
    """The robot on a floor with a faint grid, soft shadows and no horizon, in one of the LOOKS."""
    colours = LOOKS[look]
    spec = mujoco.MjSpec.from_file(str(ROOT / "scorpion" / "scene.xml"))
    grid = spec.texture("grid")
    grid.rgb1 = grid.rgb2 = colours["floor"]
    grid.mark = mujoco.mjtMark.mjMARK_EDGE
    grid.markrgb = colours["line"]
    grid.width = grid.height = 512
    floor_material = spec.material("grid")
    floor_material.reflectance = 0.0
    floor_material.specular = 0.0
    floor_material.shininess = 0.0
    floor_material.emission = colours["emission"]  # cream: with the fill light this keeps lit floor at full cream; a shadow is the same cream, a little darker
    floor_material.texrepeat = (10, 10)  # per metre: a line every 10 cm
    floor_material.texuniform = True
    floor = spec.geom("floor")
    floor.size = (0, 0, 0.05)  # no edge
    if ground is not None:  # the recorded ground instead of the plane, in the same colours
        spec.delete(floor)
        rows, cols = ground["heights"].shape
        spec.add_hfield(name="ground", nrow=rows, ncol=cols, size=[*ground["half"], ground["rise"], 0.05], userdata=ground["heights"].ravel())
        spec.worldbody.add_geom(name="ground", type=mujoco.mjtGeom.mjGEOM_HFIELD, hfieldname="ground", pos=ground["pos"], material="grid", contype=0, conaffinity=0)
    spec.add_texture(name="sky", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_FLAT, rgb1=colours["sky"], rgb2=colours["sky"], width=64, height=384)
    for light in list(spec.lights):
        spec.delete(light)
    # one soft key light from above and to the side for the shadow, and a strong fill so nothing goes dark
    spec.worldbody.add_light(pos=(0.4, -0.5, 2.0), dir=(-0.18, 0.22, -1.0), type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, castshadow=True,
                             diffuse=(colours["key"],) * 3, specular=(0.12, 0.12, 0.12), ambient=(0, 0, 0))
    spec.worldbody.add_light(pos=(-1.0, 1.0, 0.6), dir=(0.64, -0.64, -0.42), type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, castshadow=False,
                             diffuse=(colours["fill"],) * 3, specular=(0, 0, 0), ambient=(0, 0, 0))
    if ball:  # the coral ball of skill 5, moved by hand to where the recording says it was
        body = spec.worldbody.add_body(name="ball", mocap=True, pos=(0, 0, -1))
        body.add_geom(type=mujoco.mjtGeom.mjGEOM_SPHERE, size=(ball["radius_m"], 0, 0), rgba=(*ball["colour_rgb"], 1.0), contype=0, conaffinity=0)
    if item:  # the item of a grab (check_grab.py), moved and turned by hand as the recording says
        body = spec.worldbody.add_body(name="item", mocap=True, pos=(0, 0, -1))
        look = dict(rgba=(*item["colour_rgb"], 1.0), contype=0, conaffinity=0)
        x, y, z = item["size_m"]
        if item["shape"] == "box":
            body.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, size=(x / 2, y / 2, z / 2), **look)
        elif item["shape"] == "ball":
            body.add_geom(type=mujoco.mjtGeom.mjGEOM_SPHERE, size=(x / 2, 0, 0), **look)
        elif item["shape"] in ("cylinder", "capsule"):  # MuJoCo's lie along their own z: turned onto the item's axis
            k = "XYZ".index(item["axis"])
            radius = [x, y, z][(k + 1) % 3] / 2
            quat = {"X": (0.7071068, 0, 0.7071068, 0), "Y": (0.7071068, -0.7071068, 0, 0), "Z": (1, 0, 0, 0)}[item["axis"]]
            if item["shape"] == "cylinder":
                body.add_geom(type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=(radius, [x, y, z][k] / 2, 0), quat=quat, **look)
            else:  # a capsule's size is its straight part's half length
                body.add_geom(type=mujoco.mjtGeom.mjGEOM_CAPSULE, size=(radius, [x, y, z][k] / 2 - radius, 0), quat=quat, **look)
        else:
            raise ValueError(item)
    m = spec.compile()
    if ground is not None:
        m.hfield_data[:] = ground["heights"].ravel()
    m.vis.headlight.ambient[:] = 0.50
    m.vis.headlight.diffuse[:] = 0.0  # a light on the camera would make the floor's colour depend on the camera
    m.vis.headlight.specular[:] = 0.0
    m.vis.quality.shadowsize = 8192
    # The shadow map must reach past everything in view: at the default (1 m) the floor a metre from the
    # camera's target is speckled with dots.
    m.vis.map.shadowclip = 3.0
    m.vis.quality.offsamples = 8
    m.vis.rgba.fog[:] = (*colours["sky"], 1.0)
    m.vis.map.fogstart, m.vis.map.fogend = 1.5, 5.0
    m.stat.extent = 1.0
    return m

CAMERAS = {
    # distance m, azimuth relative to the robot's start heading, elevation, follows the robot
    "pet": (0.75, 145.0, -14.0, True),
    "side": (0.80, 90.0, -6.0, True),
    "top": (0.90, 90.0, -89.0, True),
    "fixed": (1.10, 145.0, -16.0, False),
    # side-on and still, for a wide frame: the walk crosses the picture, so two clips with the same --hold compare speeds
    "race": (1.10, 90.0, -12.0, False),
    # close, from the front and a little to the side: the claw and what it holds
    "claw": (0.45, 150.0, -10.0, True),
}

parser = argparse.ArgumentParser()
parser.add_argument("eval_dir")
parser.add_argument("--episode", type=int, required=True, help="the episode's index in episodes.json")
parser.add_argument("--camera", choices=sorted(CAMERAS), default="pet")
parser.add_argument("--out", required=True)
parser.add_argument("--size", default="1080x1920")
parser.add_argument("--fps", type=int, default=30)
parser.add_argument("--start", type=float, default=0.0)
parser.add_argument("--end", type=float, default=None)
parser.add_argument("--hold", type=float, default=0.0, help="for a camera that stays put: frame a path at least this long [m], so two clips can share one framing")
parser.add_argument("--look", choices=sorted(LOOKS), default="cream", help="the world's colours; the robot keeps its own")
parser.add_argument("--ground_margin", type=float, default=4.0, help="how far around the walk recorded ground is drawn [m]; the fog hides it from 5 m")
parser.add_argument("--still", type=float, default=None, help="write one PNG of this moment (seconds) instead of a video")
args = parser.parse_args()

folder = pathlib.Path(args.eval_dir)
episodes_file = json.loads((folder / "episodes.json").read_text())
meta = episodes_file["meta"]
if "item" in episodes_file["episodes"][args.episode]:  # a grab with a different item for each try
    meta["item"] = episodes_file["episodes"][args.episode]["item"]
poses = np.load(folder / "poses.npz")
i = args.episode
length = int(poses["length"][i])
rate = meta["rate_hz"]
pos, quat, joints = poses["root_pos"][: length + 1, i], poses["root_quat"][: length + 1, i], poses["joint_pos"][: length + 1, i]
good = ~np.isnan(pos[:, 0])
pos, quat, joints = pos[good], quat[good], joints[good]
if meta["quat_order"] == "xyzw":
    quat = quat[:, [3, 0, 1, 2]]

width, height = (int(v) for v in args.size.split("x"))
ball_pos = poses["ball_pos"][: length + 1, i][good] if "ball_pos" in poses else None
item_pos = item_quat = None
if "item_pos" in poses:
    item_pos, item_quat = poses["item_pos"][: length + 1, i][good], poses["item_quat"][: length + 1, i][good]
    if meta["quat_order"] == "xyzw":
        item_quat = item_quat[:, [3, 0, 1, 2]]
terrain = recorded_ground(folder, pos[:, :2], args.ground_margin)
if terrain:
    pos = pos.copy()
    pos[:, :2] -= terrain["shift"]
m = studio(meta.get("ball") if ball_pos is not None else None, args.look, terrain, meta.get("item") if item_pos is not None else None)


def aim(x: float, y: float) -> list[float]:
    """Where the camera looks for a robot at x, y: 60 mm over the ground under it."""
    return [x, y, (terrain["at"](x, y) if terrain else 0.0) + 0.06]


m.vis.global_.offwidth, m.vis.global_.offheight = width, height
names = [m.joint(j).name for j in range(1, m.njnt)]
assert names == meta["joints"], "the recording's joint order is not the model's"
d = mujoco.MjData(m)
renderer = mujoco.Renderer(m, height, width)
renderer.scene.flags[mujoco.mjtRndFlag.mjRND_FOG] = True  # the far floor fades into the sky: no horizon line
renderer.scene.flags[mujoco.mjtRndFlag.mjRND_REFLECTION] = False
cam = mujoco.MjvCamera()
distance, azimuth, elevation, follows = CAMERAS[args.camera]
cam.distance, cam.azimuth, cam.elevation = distance, azimuth, elevation

first = int(args.start * rate)
last = min(int((args.end if args.end is not None else len(pos) / rate) * rate), len(pos) - 1)
if terrain:  # on recorded ground a robot starts facing any way: turn the camera with it, so "pet" is always the same side
    w, x, y, z = quat[first]
    cam.azimuth += math.degrees(math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))
look = np.array(aim(pos[first, 0], pos[first, 1]))  # the camera starts on the robot, wherever the clip starts
cam.lookat[:] = look
if not follows:
    # A camera that stays put must hold the whole clip: aim at the middle of the robot's path and
    # stand back until every point of the path, plus the robot's own width, is inside the frame.
    path = np.array([aim(x, y) for x, y in pos[first : last + 1, :2]])
    travelled = float(np.linalg.norm(path[-1, :2] - path[0, :2]))
    if travelled > 1e-3 and travelled < args.hold:  # stretch the framed path along the walk to the asked length, from the same start
        path = np.vstack([path, np.append(path[0, :2] + (path[-1, :2] - path[0, :2]) * args.hold / travelled, path[-1, 2])])
    look[:] = (path.min(axis=0) + path.max(axis=0)) / 2
    cam.lookat[:] = look
    az, el = math.radians(cam.azimuth), math.radians(cam.elevation)
    forward = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    right = np.array([math.sin(az), -math.cos(az), 0.0])
    half_width = math.tan(math.radians(m.vis.global_.fovy) / 2) * width / height
    while cam.distance < 6.0:
        seen = path - (look - cam.distance * forward)
        if np.all(np.abs(seen @ right) + 0.20 <= 0.9 * half_width * (seen @ forward)):
            break
        cam.distance += 0.05


def place_things(t: int) -> None:
    """The ball or the item, where the recording says it was at step t."""
    if ball_pos is not None:
        d.mocap_pos[0] = ball_pos[t]
    if item_pos is not None:
        k = m.body("item").mocapid[0]
        d.mocap_pos[k], d.mocap_quat[k] = item_pos[t], item_quat[t]


frames = [min(first + int(round(k * rate / args.fps)), last) for k in range(int((last - first) / rate * args.fps) + 1)]
if args.still is not None:
    t = min(int(args.still * rate), len(pos) - 1)
    d.qpos[:3], d.qpos[3:7], d.qpos[7:] = pos[t], quat[t], joints[t]
    place_things(t)
    mujoco.mj_forward(m, d)
    cam.lookat[:] = aim(pos[t, 0], pos[t, 1])
    renderer.update_scene(d, cam)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-i", "-", "-frames:v", "1", args.out],
                   input=renderer.render().tobytes(), check=True)
    print(f"{args.out}: episode {i} at {t / rate:.2f} s")
    raise SystemExit
ffmpeg = subprocess.Popen(
    ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(args.fps),
     "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", args.out],
    stdin=subprocess.PIPE,
)
for t in frames:
    d.qpos[:3], d.qpos[3:7], d.qpos[7:] = pos[t], quat[t], joints[t]
    place_things(t)
    mujoco.mj_forward(m, d)
    if follows:  # a slight lag, so the robot moves in the frame
        look += 0.15 * (np.array(aim(pos[t, 0], pos[t, 1])) - look)
        cam.lookat[:] = look
    renderer.update_scene(d, cam)
    ffmpeg.stdin.write(renderer.render().tobytes())
ffmpeg.stdin.close()
ffmpeg.wait()
print(f"{args.out}: {len(frames)} frames, {len(frames) / args.fps:.1f} s, episode {i}, steps {first} to {last} of {length}")
