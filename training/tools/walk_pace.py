"""Each walk's lens height and pace from recorded walk-ups (check_approach.py --record_dir).

Body height and the lens's true height over the floor (body pose + the lens 70 mm ahead and 31.5 mm up, rotated by
the body), averaged over every step the robot is walking (asked speed not zero, before its stop). 0110's lens height
is the body height + 31.5 mm.
Pace: the distance walked along the asked direction over the distance asked (sum over steps and robots), as 0110's
162 for 132, either in the blind end ("blind": after the last frame that changed the robot's belief, up to its stop;
0110's) or at the crawl ("near": the believed place under 0.30 m ahead). PACE_TAKEN is the --walked_per_asked the
walk-up took, needed to tell a frame from the belief moved by what was asked.
    uv run --with numpy python training/tools/walk_pace.py blind FOLDER:PACE_TAKEN...   (research 0137, 0138; "pace.py" there)
"""
import json
import sys

import numpy as np

LENS = np.array([0.070, 0.0, 0.0315])
DT = 0.02


def rot(q, v, order):
    if order == "wxyz":
        w, x, y, z = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    else:
        x, y, z, w = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    t = 2 * np.cross(np.stack([x, y, z], -1), v)
    return v + w[..., None] * t + np.cross(np.stack([x, y, z], -1), t)


MODE = sys.argv[1]  # "blind" (after the last frame) or "near" (believed place under 0.30 m)
for arg in sys.argv[2:]:  # FOLDER:PACE_THE_WALK_UP_TOOK
    f, WPA = arg.split(":")[0], float(arg.split(":")[1])
    e = json.load(open(f + "/episodes.json"))
    p = np.load(f + "/poses.npz")
    order = e["meta"]["quat_order"]
    pos, quat, asked, bel = p["root_pos"], p["root_quat"], p["asked"], p["believed"]
    T, K = pos.shape[:2]
    lens_z, body_z, walked, asked_d, n_rob = [], [], 0.0, 0.0, 0
    per = []
    for k, ep in enumerate(e["episodes"]):
        if not ep["stopped"] or ep["fell"]:
            continue
        n_rob += 1
        stop = int(round(ep["seconds_to_stop"] / DT))
        lz = pos[: stop, k, 2] + rot(quat[: stop, k], LENS, order)[:, 2]
        moving = np.abs(asked[1 : stop + 1, k]).sum(1) > 0
        lens_z.append(lz[moving]); body_z.append(pos[: stop, k, 2][moving])
        w_k = a_k = 0.0
        # the blind end: after the last frame that changed the belief (a belief that is not the last one moved by what was asked)
        last = 0
        for t in range(stop):
            x, y = bel[t, k, 0] - asked[t + 1, k, 0] * DT * WPA, bel[t, k, 1] - asked[t + 1, k, 1] * DT * WPA
            a_ = -asked[t + 1, k, 2] * DT
            pred = np.array([np.cos(a_) * x - np.sin(a_) * y, np.sin(a_) * x + np.cos(a_) * y])
            if np.abs(pred - bel[t + 1, k]).max() > 1e-4:
                last = t + 1
        for t in range(stop):
            a = asked[t + 1, k, :2]  # the speeds asked over the step from pose t to t + 1 (recorded with pose t + 1)
            if (t < last if MODE == "blind" else bel[t, k, 0] > 0.30) or not np.any(a):
                continue
            fwd = rot(quat[t, k], np.array([1.0, 0, 0]), order)[:2]
            yaw = np.arctan2(fwd[1], fwd[0])
            d = pos[t + 1, k, :2] - pos[t, k, :2]
            c, s = np.cos(yaw), np.sin(yaw)
            d_b = np.array([c * d[0] + s * d[1], -s * d[0] + c * d[1]])
            n = np.linalg.norm(a)
            w_k += float(d_b @ (a / n)); a_k += n * DT
        walked += w_k; asked_d += a_k
        if a_k > 0:
            per.append(w_k / a_k)
    lz, bz = np.concatenate(lens_z), np.concatenate(body_z)
    per = np.array(per)
    print(f"{f}: {e['meta']['run']} it {e['meta']['iteration']}, {n_rob} robots | body {bz.mean()*1000:.1f} mm, lens {lz.mean()*1000:.1f} mm "
          f"(sd {lz.std()*1000:.1f}) | crawl walked {walked*1000/n_rob:.0f} mm for {asked_d*1000/n_rob:.0f} asked a robot, pace {walked/asked_d:.3f} "
          f"(robots p10 {np.percentile(per,10):.2f}, p50 {np.median(per):.2f}, p90 {np.percentile(per,90):.2f})")
