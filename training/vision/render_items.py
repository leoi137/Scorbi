"""Pictures of small items on a floor, drawn from where the robot's camera sits, each with its boxes.

MuJoCo draws the robot of scorpion/scene.xml in a room: a floor, four walls, furniture, a rug, other things lying about, and
up to six items of the classes the simulator can make (pen_like, battery, ball, block, tube). The camera is the lens of the
Radxa Camera 8M 219 where the CAD puts it: on the body's centre line, at the face, 31.5 mm over the hip axes (cad/parts.py
CAM_Z 94.5 - HIP_Z 63), looking level. Standing as the model stands (base 73.5 mm up) that is 105 mm over the floor.

What is random in every picture: the floor (get_textures.py; `val` uses floors no training picture has), the room, the
lights, how the body stands (height, bow, lean), where the arm is, the items and their colours, blur, noise, exposure.
What is not modelled: the lens's distortion and focus, real labels and print on the items, soft items.

Every box is the box round the item's pixels that are in view. An item with fewer than SEEN pixels in view has no box.

Usage:
  MUJOCO_GL=egl python render_items.py <textures dir> <out dir> --split train --count 24000 --workers 24
Writes <out>/images/<split>/<n>.jpg (640 x 480) and <out>/<split>.jsonl, one picture a line. Rerun to resume.
"""
import argparse
import colorsys
import io
import json
import math
import multiprocessing
import pathlib

import mujoco
import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
STAND = json.loads((ROOT / "scorpion" / "model.json").read_text())["stand"]
LENS = np.array([0.070, 0.0, 0.0315])  # in the base frame [m]: 1 mm ahead of the face, so the head shell is behind the picture
FOVY = 49.0  # degrees, from Radxa's page. At 4:3 that makes 62.6 across (Radxa: 62)
W, H, OVER = 640, 480, 2  # drawn at twice the size and shrunk: thin items keep their edges
SEEN, AREA = 16, 36  # an item gets a box with this many of its pixels in view and a box this large, in the 640 x 480 picture
RENDERED = ("pen_like", "battery", "ball", "block", "tube")
ALONG_X = (0.7071068, 0.0, 0.7071068, 0.0)  # MuJoCo's cylinders lie along their own z: turned onto x


def bright(rng, s=(0.55, 1.0), v=(0.55, 1.0)):
    return colorsys.hsv_to_rgb(rng.uniform(), rng.uniform(*s), rng.uniform(*v))


def grey(rng, lo=0.05, hi=0.95):
    g = rng.uniform(lo, hi)
    return (g, g, g)


METAL = (0.72, 0.72, 0.74)


def rod(segments):
    """Parts of a round thing lying along x. Each segment: x0, x1, radius, colour, and 'tip' for one that narrows to a point at x1."""
    parts = []
    for x0, x1, r, rgb, *kind in segments:
        if kind and kind[0] == "tip":  # half an ellipsoid shows: its middle is at x0
            parts.append(dict(type="ell", size=(r, r, abs(x1 - x0)), pos=(x0, 0, 0), rgb=rgb))
        else:
            parts.append(dict(type="cyl", size=(r, abs(x1 - x0) / 2), pos=((x0 + x1) / 2, 0, 0), rgb=rgb))
    return parts


def pen(rng):
    kind = rng.choice(["ballpoint", "pencil", "marker", "crayon"], p=[0.35, 0.3, 0.2, 0.15])
    if kind == "ballpoint":
        L, r = rng.uniform(0.125, 0.150), rng.uniform(0.0038, 0.0055)
        barrel = [(0.95, 0.95, 0.95), (0.08, 0.08, 0.1), (0.1, 0.2, 0.7), bright(rng), grey(rng, 0.5, 0.8)][rng.choice(5, p=[0.25, 0.15, 0.2, 0.25, 0.15])]
        cap, c = rng.uniform(0.030, 0.045), [(0.1, 0.2, 0.7), (0.08, 0.08, 0.1), (0.8, 0.1, 0.1), bright(rng)][rng.integers(4)]
        seg = [(-L / 2 + 0.010, -L / 2, r * 0.8, METAL, "tip"), (-L / 2 + 0.010, L / 2 - cap, r, barrel), (L / 2 - cap, L / 2, r * 1.12, c)]
    elif kind == "pencil":
        L, r = rng.uniform(0.080, 0.190), rng.uniform(0.0034, 0.0038)
        body = [(0.95, 0.75, 0.1), bright(rng), (0.1, 0.1, 0.1), (0.8, 0.65, 0.45)][rng.choice(4, p=[0.55, 0.25, 0.1, 0.1])]
        seg = [(-L / 2 + 0.014, -L / 2, r, (0.85, 0.68, 0.45), "tip"), (-L / 2 + 0.003, -L / 2 - 0.001, r * 0.35, (0.15, 0.15, 0.15), "tip")]
        if rng.uniform() < 0.8:  # a ferrule and a rubber
            seg += [(-L / 2 + 0.014, L / 2 - 0.020, r, body), (L / 2 - 0.020, L / 2 - 0.008, r * 1.04, [METAL, (0.8, 0.65, 0.3)][rng.integers(2)]),
                    (L / 2 - 0.008, L / 2, r, (0.9, 0.5, 0.55))]
        else:
            seg += [(-L / 2 + 0.014, L / 2, r, body)]
    elif kind == "marker":
        L, r = rng.uniform(0.115, 0.140), rng.uniform(0.006, 0.009)
        barrel, c, cap = [(0.95, 0.95, 0.95), (0.08, 0.08, 0.1), grey(rng, 0.4, 0.8), bright(rng)][rng.integers(4)], bright(rng), rng.uniform(0.035, 0.048)
        seg = [(-L / 2, -L / 2 + 0.006, r * 0.9, c), (-L / 2 + 0.006, L / 2 - cap, r, barrel), (L / 2 - cap, L / 2, r * 1.08, c)]
    else:
        L, r, wax = rng.uniform(0.055, 0.092), rng.uniform(0.0038, 0.0042), bright(rng, s=(0.7, 1.0))
        paper = tuple(0.65 * c + 0.35 for c in wax)
        seg = [(-L / 2 + 0.008, -L / 2, r * 0.9, wax, "tip"), (-L / 2 + 0.008, L / 2, r, wax), (-0.30 * L, 0.38 * L, r + 0.0002, paper)]
    return dict(cls="pen_like", kind=kind, parts=rod(seg), radius=L / 2, rest=r * 1.12, gloss=rng.uniform(0.1, 0.7))


def battery(rng):
    kind = rng.choice(["AA", "AAA", "C"], p=[0.5, 0.4, 0.1])
    r, L = {"AA": (rng.uniform(0.0070, 0.00725), rng.uniform(0.049, 0.0505)), "AAA": (rng.uniform(0.0050, 0.00525), rng.uniform(0.0435, 0.0445)),
            "C": (rng.uniform(0.0125, 0.0131), rng.uniform(0.049, 0.050))}[kind]
    look = rng.integers(5)
    a, b, cut = [((0.08, 0.08, 0.08), (0.75, 0.45, 0.2), 0.28), ((0.75, 0.75, 0.77), (0.08, 0.08, 0.08), 0.3), (bright(rng), (0.8, 0.8, 0.82), 0.2),
                 ((0.1, 0.5, 0.2), (0.1, 0.5, 0.2), 0.5), (bright(rng, v=(0.3, 0.9)), (0.95, 0.95, 0.95), rng.uniform(0.3, 0.6))][look]
    x = -L / 2 + (1 - cut) * L
    seg = [(-L / 2 - 0.0004, -L / 2, r * 0.9, METAL), (-L / 2, x, r, a), (x, L / 2, r, b), (L / 2, L / 2 + 0.0004, r * 0.9, METAL), (L / 2, L / 2 + 0.0018, r * 0.35, METAL)]
    return dict(cls="battery", kind=kind, parts=rod(seg), radius=L / 2 + 0.002, rest=r, gloss=rng.uniform(0.3, 0.9), stands=0.08, ends=(-L / 2 - 0.0004, L / 2 + 0.0018), plan=r)


def ball(rng):
    kind = rng.choice(["ping-pong", "bouncy", "marble", "tennis", "golf"], p=[0.25, 0.35, 0.15, 0.1, 0.15])
    r, rgb, gloss = {"ping-pong": (0.020, [(0.97, 0.97, 0.95), (0.98, 0.55, 0.1)][rng.integers(2)], 0.3), "bouncy": (rng.uniform(0.0125, 0.0225), bright(rng), 0.6),
                     "marble": (rng.uniform(0.007, 0.009), bright(rng, v=(0.3, 0.9)), 0.95), "tennis": (0.033, (0.8, 0.9, 0.25), 0.02), "golf": (0.0213, (0.96, 0.96, 0.96), 0.4)}[kind]
    return dict(cls="ball", kind=kind, parts=[dict(type="sph", size=(r,), pos=(0, 0, 0), rgb=rgb)], radius=r, rest=r, gloss=gloss)


def block(rng):
    a = rng.uniform(0.008, 0.020)
    half = (a, a, a) if rng.uniform() < 0.7 else tuple(a * rng.uniform(0.6, 1.6, 3))
    rgb = [bright(rng, s=(0.7, 1.0)), (0.85, 0.7, 0.5), (0.95, 0.95, 0.93)][rng.choice(3, p=[0.7, 0.2, 0.1])]
    return dict(cls="block", kind="block", parts=[dict(type="box", size=half, pos=(0, 0, 0), rgb=rgb)], radius=math.hypot(half[0], half[1]), rest=half[2], gloss=rng.uniform(0.05, 0.6))


def tube(rng):
    kind = rng.choice(["glue stick", "lip balm"])
    r, L = (rng.uniform(0.010, 0.0135), rng.uniform(0.080, 0.110)) if kind == "glue stick" else (rng.uniform(0.0075, 0.0082), rng.uniform(0.064, 0.070))
    body, cap = ((0.96, 0.96, 0.96), bright(rng)) if rng.uniform() < 0.6 else (bright(rng), [(0.96, 0.96, 0.96), bright(rng)][rng.integers(2)])
    n = L * rng.uniform(0.25, 0.35)
    seg = [(-L / 2, -L / 2 + 0.005, r * 0.95, cap), (-L / 2 + 0.005, L / 2 - n, r, body), (L / 2 - n, L / 2, r * 1.03, cap)]
    return dict(cls="tube", kind=kind, parts=rod(seg), radius=L / 2, rest=r * 1.03, gloss=rng.uniform(0.2, 0.7), stands=0.25, ends=(-L / 2, L / 2), plan=r * 1.03)


def other(rng):
    """A thing that is none of the classes: it gets no box, so the detector learns to leave it."""
    kind = rng.choice(["cup", "bottle", "book", "paper", "remote", "carton", "phone"])
    if kind == "cup":
        r, h = rng.uniform(0.030, 0.045), rng.uniform(0.080, 0.110)
        return dict(parts=rod([(-h / 2, h / 2, r, [bright(rng), grey(rng, 0.6, 1.0)][rng.integers(2)])]), radius=h / 2, rest=r, stands=0.8, ends=(-h / 2, h / 2), plan=r, gloss=0.5)
    if kind == "bottle":
        r, h, n, c = rng.uniform(0.028, 0.040), rng.uniform(0.150, 0.220), rng.uniform(0.030, 0.050), [bright(rng, s=(0.2, 0.7)), grey(rng, 0.5, 0.9)][rng.integers(2)]
        seg = [(-h / 2, h / 2 - n, r, c), (h / 2 - n, h / 2 - 0.012, 0.013, c), (h / 2 - 0.012, h / 2, 0.015, bright(rng))]
        return dict(parts=rod(seg), radius=h / 2, rest=r, stands=0.6, ends=(-h / 2, h / 2), plan=r, gloss=0.8)
    half, rgb = {"book": ((rng.uniform(0.07, 0.11), rng.uniform(0.10, 0.15), rng.uniform(0.008, 0.025)), bright(rng, s=(0.2, 0.9), v=(0.2, 0.9))),
                 "paper": ((0.105, 0.1485, 0.0002), (0.95, 0.95, 0.93)), "remote": ((0.022, 0.090, 0.009), grey(rng, 0.03, 0.3)),
                 "carton": ((rng.uniform(0.05, 0.2), rng.uniform(0.05, 0.2), rng.uniform(0.04, 0.15)), (0.72, 0.58, 0.4)), "phone": ((0.036, 0.075, 0.004), grey(rng, 0.02, 0.15))}[kind]
    return dict(parts=[dict(type="box", size=half, pos=(0, 0, 0), rgb=rgb)], radius=math.hypot(half[0], half[1]), rest=half[2], gloss=rng.uniform(0.05, 0.6))


MAKERS = dict(pen_like=pen, battery=battery, ball=ball, block=block, tube=tube)


def turn_z(a):
    return np.array([math.cos(a / 2), 0, 0, math.sin(a / 2)])


def turn_y(a):
    return np.array([math.cos(a / 2), 0, math.sin(a / 2), 0])


def turn_x(a):
    return np.array([math.cos(a / 2), math.sin(a / 2), 0, 0])


def times(q, p):
    out = np.zeros(4)
    mujoco.mju_mulQuat(out, np.asarray(q, float), np.asarray(p, float))
    return out


def from_axes(x, y):
    """The quaternion of a frame whose x and y axes are these."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    out = np.zeros(4)
    mujoco.mju_mat2Quat(out, np.column_stack([x, y, np.cross(x, y)]).ravel())
    return out


class Scene:
    def __init__(self, rng, textures: pathlib.Path, index: dict, split: str):
        self.rng, self.dir, self.n = rng, textures, 0
        self.spec = spec = mujoco.MjSpec.from_file(str(ROOT / "scorpion" / "scene.xml"))
        for light in list(spec.lights):
            spec.delete(light)
        pool = lambda p, s=None: sorted(k for k, v in index.items() if v["pool"] == p and (s is None or v["split"] == s))  # noqa: E731
        floors, self.info = pool("floor", split), {}

        # the floor
        self.floor = str(rng.choice(floors))
        floor = spec.geom("floor")
        floor.size, floor.material = (0, 0, 0.05), self.textured(self.floor, index[self.floor]["size_m"], shine=rng.uniform() < 0.15)

        # the room: a box of four walls round the robot, turned any way. The robot is at the origin, facing +x.
        back, front, right, left = rng.uniform(0.3, 3.0), rng.uniform(0.35, 4.5), rng.uniform(0.3, 3.0), rng.uniform(0.3, 3.0)
        self.yaw = rng.uniform(0, 2 * math.pi)
        self.box = (-back, front, -right, left)
        self.room = room = spec.worldbody.add_body(name="room", quat=turn_z(self.yaw))
        tall = rng.uniform(2.2, 2.8)
        one = self.wall_look(index, pool("wall"))
        board = dict(rgb=[(0.95, 0.95, 0.93), (0.6, 0.45, 0.3), grey(rng, 0.2, 0.9)][rng.choice(3, p=[0.6, 0.2, 0.2])], h=rng.uniform(0.03, 0.07)) if rng.uniform() < 0.7 else None
        for (x, y), inward, wide in (((front, (left - right) / 2), (-1, 0, 0), (left + right) / 2), ((-back, (left - right) / 2), (1, 0, 0), (left + right) / 2),
                                     (((front - back) / 2, left), (0, -1, 0), (front + back) / 2), (((front - back) / 2, -right), (0, 1, 0), (front + back) / 2)):
            along = np.cross((0, 0, 1), inward)
            look = one if rng.uniform() < 0.8 else self.wall_look(index, pool("wall"))
            room.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE, size=(wide, tall / 2, 1), pos=(x, y, tall / 2), quat=from_axes(along, (0, 0, 1)), contype=0, conaffinity=0, **look)
            if board:
                room.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, size=(wide, 0.006, board["h"]), pos=(x + 0.006 * inward[0], y + 0.006 * inward[1], board["h"]),
                              quat=from_axes(along, np.cross((0, 0, 1), along)), material=self.plain(board["rgb"], 0.3), contype=0, conaffinity=0)

        # furniture, never over the robot
        self.taken = []  # (x, y, radius) in the world: nothing else is put there
        for _ in range(rng.integers(0, 7)):
            self.furniture()

        # a rug
        self.rug = None
        if rng.uniform() < 0.35:
            name = str(rng.choice(pool("rug") + [k for k in floors if index[k].get("made")]))
            cx, cy, hx, hy, t = rng.uniform(-back, front), rng.uniform(-right, left), rng.uniform(0.3, 1.2), rng.uniform(0.3, 1.2), rng.uniform(0.0015, 0.006)
            room.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, size=(hx, hy, t), pos=(cx, cy, t), material=self.textured(name, index[name]["size_m"]), contype=0, conaffinity=0)
            self.rug = (cx, cy, hx, hy, 2 * t)

        # lights: one from above and a side, one to fill, and the light of the room on everything
        warm = rng.uniform(-1, 1)
        tint = np.array([1 + 0.12 * warm, 1.0, 1 - 0.15 * warm])
        key, a = rng.uniform(0.25, 0.9), rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.1, 1.2)
        spec.worldbody.add_light(pos=(0, 0, 3), dir=(lean * math.cos(a), lean * math.sin(a), -1), type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, castshadow=bool(rng.uniform() < 0.7),
                                 diffuse=key * tint, specular=(0.2 * key,) * 3, ambient=(0, 0, 0))
        spec.worldbody.add_light(pos=(0, 0, 3), dir=(-lean * math.cos(a), -lean * math.sin(a), -1.5), type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, castshadow=False,
                                 diffuse=rng.uniform(0.05, 0.35) * tint, specular=(0, 0, 0), ambient=(0, 0, 0))
        self.ambient = rng.uniform(0.2, 0.6) * tint

        # the camera, on the body
        spec.body("base").add_camera(name="lens", pos=LENS, quat=from_axes((0, -1, 0), (0, 0, 1)), fovy=FOVY)

    def name(self) -> str:
        self.n += 1
        return f"made{self.n}"

    def plain(self, rgb, gloss=0.2) -> str:
        name = self.name()
        self.spec.add_material(name=name, rgba=(*rgb, 1.0), specular=gloss, shininess=gloss, reflectance=0.0)
        return name

    def textured(self, texture: str, size_m: float, shine: bool = False) -> str:
        rng, name = self.rng, self.name()
        if texture not in self.info:
            self.spec.add_texture(name=texture, type=mujoco.mjtTexture.mjTEXTURE_2D, file=str(self.dir / f"{texture}.png"))
            self.info[texture] = True
        material = self.spec.add_material(name=name, rgba=(*rng.uniform(0.75, 1.0, 3), 1.0), texuniform=True, texrepeat=(rng.uniform(0.7, 1.4) / size_m,) * 2,
                                          specular=rng.uniform(0, 0.3), shininess=rng.uniform(0, 0.5), reflectance=rng.uniform(0.02, 0.15) if shine else 0.0)
        textures = list(material.textures)
        textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = texture
        material.textures = textures
        return name

    def wall_look(self, index, walls) -> dict:
        rng = self.rng
        if rng.uniform() < 0.65:  # paint
            rgb = [(0.93, 0.93, 0.9), (0.9, 0.86, 0.78), bright(rng, s=(0.05, 0.35), v=(0.6, 0.95)), grey(rng, 0.3, 0.95)][rng.choice(4, p=[0.35, 0.25, 0.25, 0.15])]
            return dict(material=self.plain(rgb, 0.05))
        name = str(rng.choice(walls))
        return dict(material=self.textured(name, index[name]["size_m"]))

    def to_world(self, x, y):
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        return c * x - s * y, s * x + c * y

    def to_room(self, x, y):
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        return c * x + s * y, -s * x + c * y

    def furniture(self):
        rng, room = self.rng, self.room
        back, front, right, left = -self.box[0], self.box[1], -self.box[2], self.box[3]
        x, y = rng.uniform(-back, front), rng.uniform(-right, left)
        rgb = [(rng.uniform(0.25, 0.7),) + tuple(rng.uniform(0.15, 0.5, 2)), grey(rng, 0.05, 0.95), bright(rng, s=(0.1, 0.8), v=(0.2, 0.9))][rng.integers(3)]
        material, geoms = self.plain(tuple(sorted(rgb, reverse=True)) if rng.uniform() < 0.4 else rgb, rng.uniform(0, 0.5)), []
        if rng.uniform() < 0.55:  # a cabinet or a sofa, some of them on feet with a dark gap under them
            hx, hy, hz, up = rng.uniform(0.15, 0.6), rng.uniform(0.15, 0.5), rng.uniform(0.15, 0.6), rng.uniform(0.03, 0.15) if rng.uniform() < 0.5 else 0.0
            geoms.append(dict(type=mujoco.mjtGeom.mjGEOM_BOX, size=(hx, hy, hz), pos=(x, y, hz + up)))
            if up:
                geoms += [dict(type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=(0.02, up / 2, 0), pos=(x + i * (hx - 0.04), y + j * (hy - 0.04), up / 2)) for i in (-1, 1) for j in (-1, 1)]
        else:  # a chair or a table: four legs and a top
            hx, hy, hz, r = rng.uniform(0.18, 0.6), rng.uniform(0.18, 0.6), rng.uniform(0.35, 0.75), rng.uniform(0.012, 0.03)
            leg = mujoco.mjtGeom.mjGEOM_CYLINDER if rng.uniform() < 0.5 else mujoco.mjtGeom.mjGEOM_BOX
            geoms += [dict(type=leg, size=(r, hz / 2, 0) if leg == mujoco.mjtGeom.mjGEOM_CYLINDER else (r, r, hz / 2), pos=(x + i * hx, y + j * hy, hz / 2)) for i in (-1, 1) for j in (-1, 1)]
            geoms.append(dict(type=mujoco.mjtGeom.mjGEOM_BOX, size=(hx + r, hy + r, 0.015), pos=(x, y, hz + 0.015)))
        wx, wy = self.to_world(x, y)
        radius = math.hypot(hx, hy) + 0.03
        if math.hypot(wx, wy) < radius + 0.30:  # it would stand on the robot
            return
        self.taken.append((wx, wy, radius))
        for g in geoms:
            room.add_geom(material=material, contype=0, conaffinity=0, **g)

    def free(self, x, y, radius) -> bool:
        rx, ry = self.to_room(x, y)
        if not (self.box[0] + radius + 0.02 < rx < self.box[1] - radius - 0.02 and self.box[2] + radius + 0.02 < ry < self.box[3] - radius - 0.02):
            return False
        return all(math.hypot(x - a, y - b) > radius + r + 0.005 for a, b, r in self.taken)

    def put(self, thing: dict, x: float, y: float, prefix: str) -> list[str]:
        """Lay the thing on the floor (or the rug) at x, y, turned any way; some kinds stand on end. Returns its geoms' names."""
        rng = self.rng
        up = 0.0
        if self.rug:
            rx, ry = self.to_room(x, y)
            if abs(rx - self.rug[0]) < self.rug[2] and abs(ry - self.rug[1]) < self.rug[3]:
                up = self.rug[4]
        quat, z = turn_z(rng.uniform(0, 2 * math.pi)), up + thing["rest"]
        if rng.uniform() < thing.get("stands", 0.0):
            quat, z, thing["radius"], thing["stood"] = times(quat, turn_y(-math.pi / 2)), up - thing["ends"][0], thing["plan"], True
        body, names = self.spec.worldbody.add_body(pos=(x, y, z), quat=quat), []
        kinds = dict(cyl=mujoco.mjtGeom.mjGEOM_CYLINDER, ell=mujoco.mjtGeom.mjGEOM_ELLIPSOID, box=mujoco.mjtGeom.mjGEOM_BOX, sph=mujoco.mjtGeom.mjGEOM_SPHERE)
        for k, part in enumerate(thing["parts"]):
            names.append(f"{prefix}_{k}")
            size = tuple(part["size"]) + (0,) * (3 - len(part["size"]))
            body.add_geom(name=names[-1], type=kinds[part["type"]], size=size, pos=part["pos"], quat=ALONG_X if part["type"] in ("cyl", "ell") else (1, 0, 0, 0),
                          material=self.plain(part["rgb"], thing.get("gloss", 0.3)), contype=0, conaffinity=0)
        self.taken.append((x, y, thing["radius"]))
        return names


def camera_work(rng, picture: np.ndarray) -> Image.Image:
    """What a small camera does to a picture: exposure, colour cast, blur, shake, noise, and JPEG."""
    a = picture.astype(np.float32) / 255
    a = np.clip(a * rng.uniform(0.65, 1.25) * rng.normal(1, 0.04, 3), 0, 1) ** rng.uniform(0.8, 1.25)
    image = Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BOX)
    if rng.uniform() < 0.7:
        image = image.filter(ImageFilter.GaussianBlur(rng.uniform(0, 1.0)))
    if rng.uniform() < 0.25:  # shake: a line of equal weights through the middle of a 9 x 9 kernel
        n, angle, kernel = int(rng.integers(2, 5)), rng.uniform(0, math.pi), np.zeros((9, 9))
        for t in np.linspace(-n, n, 4 * n + 1):
            kernel[int(round(4 + t * math.sin(angle))), int(round(4 + t * math.cos(angle)))] = 1
        a = np.asarray(image, np.float32)
        pad = np.pad(a, ((4, 4), (4, 4), (0, 0)), mode="edge")
        a = sum(kernel[i, j] * pad[i:i + H, j:j + W] for i in range(9) for j in range(9) if kernel[i, j]) / kernel.sum()
        image = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    a = np.asarray(image, np.float32) + rng.normal(0, rng.uniform(0, 7), (H, W, 3))
    out = io.BytesIO()
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(out, "JPEG", quality=int(rng.integers(55, 96)))
    return Image.open(io.BytesIO(out.getvalue()))


def one(job):
    textures, out, split, seed, n = job
    rng = np.random.default_rng([seed, n])
    index = json.loads((textures / "textures.json").read_text())
    scene = Scene(rng, textures, index, split)

    # how the robot stands: lower or higher, bowed (as the grab bows), leaning; the arm anywhere half the time
    z, lean = rng.uniform(0.045, 0.085), float(np.clip(rng.normal(0, math.radians(2.5)), -0.1, 0.1))
    bow = rng.uniform(math.radians(6), math.radians(14)) if rng.uniform() < 0.25 else float(np.clip(rng.normal(0, math.radians(4)), -0.2, 0.2))
    quat = times(turn_y(bow), turn_x(lean))
    turned = np.zeros(3)
    mujoco.mju_rotVecQuat(turned, LENS, quat)
    lens = np.array([0, 0, z]) + turned

    # the items, in front of the camera, and the other things
    many = 0 if rng.uniform() < 0.12 else int(rng.choice([1, 2, 3, 4, 5, 6], p=[0.25, 0.25, 0.2, 0.15, 0.1, 0.05]))
    things = [MAKERS[str(rng.choice(RENDERED))](rng) for _ in range(many)] + [other(rng) for _ in range(rng.integers(0, 4))]
    placed = []
    for k, thing in enumerate(things):
        for _ in range(20):
            d, az = 0.12 + 1.6 * rng.uniform() ** 1.6, rng.uniform(-math.radians(36), math.radians(36))
            x, y = lens[0] + d * math.cos(az), lens[1] + d * math.sin(az)
            if scene.free(x, y, thing["radius"]):
                placed.append((thing, scene.put(thing, x, y, f"thing{k}"), x, y))
                break

    m = scene.spec.compile()
    m.vis.headlight.ambient[:], m.vis.headlight.diffuse[:], m.vis.headlight.specular[:] = scene.ambient, 0, 0
    m.vis.quality.shadowsize, m.vis.map.shadowclip, m.vis.quality.offsamples = 4096, 3.0, 4
    m.stat.extent, m.vis.map.znear, m.vis.map.zfar = 1.0, 0.004, 30.0
    m.vis.global_.offwidth, m.vis.global_.offheight = W * OVER, H * OVER
    d = mujoco.MjData(m)
    d.qpos[:3], d.qpos[3:7] = (0, 0, z), quat
    for name, angle in STAND["joints"].items():
        joint = m.joint(name)
        if name in ("arm_shoulder", "arm_elbow", "claw") and rng.uniform() < 0.5:
            angle = rng.uniform(*joint.range)
        d.qpos[joint.qposadr[0]] = float(np.clip(angle + rng.normal(0, 0.05), *joint.range))
    mujoco.mj_forward(m, d)

    renderer = mujoco.Renderer(m, H * OVER, W * OVER)
    renderer.update_scene(d, camera="lens")
    picture = renderer.render().copy()
    renderer.enable_segmentation_rendering()
    renderer.update_scene(d, camera="lens")
    seg = renderer.render()
    renderer.close()
    owner = np.full(m.ngeom + 1, -1)
    for k, (thing, names, x, y) in enumerate(placed):
        if "cls" in thing:
            owner[[m.geom(g).id for g in names]] = k
    seen = np.where(seg[..., 1] == int(mujoco.mjtObj.mjOBJ_GEOM), owner[np.clip(seg[..., 0], -1, m.ngeom - 1)], -1)

    boxes = []
    for k, (thing, names, x, y) in enumerate(placed):
        if "cls" not in thing:
            continue
        ys, xs = np.nonzero(seen == k)
        if len(xs) < SEEN * OVER * OVER:
            continue
        x0, x1, y0, y1 = xs.min() / OVER, (xs.max() + 1) / OVER, ys.min() / OVER, (ys.max() + 1) / OVER
        if (x1 - x0) * (y1 - y0) < AREA:
            continue
        ahead, left = x - lens[0], y - lens[1]
        boxes.append(dict(cls=thing["cls"], kind=thing["kind"], stood=bool(thing.get("stood", False)), box=[round(float(v), 5) for v in (x0 / W, y0 / H, x1 / W, y1 / H)],
                          pixels=int(len(xs) / OVER / OVER), cut=bool(x0 <= 0 or y0 <= 0 or x1 >= W or y1 >= H),
                          distance_m=round(math.hypot(ahead, left), 4), direction_deg=round(math.degrees(math.atan2(left, ahead)), 3), radius_m=round(float(thing["radius"]), 4)))

    path = out / "images" / split / f"{n:06d}.jpg"
    camera_work(rng, picture).save(path, "JPEG", quality=92)
    axis = -d.cam_xmat[m.camera("lens").id].reshape(3, 3)[:, 2]  # where the lens points
    return dict(src="render", id=f"{split}/{n:06d}", w=W, h=H, floor=scene.floor, rug=scene.rug is not None, boxes=boxes, things=len(placed),
                lens_height_m=round(float(d.cam_xpos[m.camera("lens").id][2]), 4), lens_down_deg=round(math.degrees(math.asin(-axis[2])), 3), lean_deg=round(math.degrees(lean), 3),
                lens_axes=[round(float(v), 5) for v in d.cam_xmat[m.camera("lens").id]])  # the camera's right, up and back in the world, row by row of a 3 x 3


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("textures", type=pathlib.Path)
    parser.add_argument("out", type=pathlib.Path)
    parser.add_argument("--split", choices=["train", "val"], default="train")
    parser.add_argument("--count", type=int, default=24)
    parser.add_argument("--seed", type=int, default=None, help="default: 1 for train, 2 for val")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    seed = args.seed if args.seed is not None else {"train": 1, "val": 2}[args.split]
    (args.out / "images" / args.split).mkdir(parents=True, exist_ok=True)
    rows = args.out / f"{args.split}.jsonl"
    have = {json.loads(line)["id"] for line in rows.read_text().splitlines()} if rows.exists() else set()
    jobs = [(args.textures.resolve(), args.out, args.split, seed, n) for n in range(args.count) if f"{args.split}/{n:06d}" not in have]
    with multiprocessing.get_context("spawn").Pool(args.workers) as pool, rows.open("a") as f:
        for k, row in enumerate(pool.imap_unordered(one, jobs, chunksize=4), 1):
            f.write(json.dumps(row) + "\n")
            if k % 500 == 0:
                f.flush()
                print(k, "of", len(jobs), flush=True)
    done = len(rows.read_text().splitlines())
    print("RENDERS", "COMPLETE" if done == args.count else "INCOMPLETE", done, "of", args.count, flush=True)
