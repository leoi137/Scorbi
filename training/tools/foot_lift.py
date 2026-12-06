"""How high do the feet go? From recorded terrain walks (check_terrain.py --record_dir), by forward kinematics.
    python foot_lift.py <scorbi checkout> <walks folder>...
For each folder and group of tiles: the height of each foot's underside over the ground straight under it, over all
steps of all walks in the group: the median, and the 90th and 99th percentile (how high a swing goes)."""
import json, pathlib, sys
import mujoco, numpy as np
root = pathlib.Path(sys.argv[1])
m = mujoco.MjModel.from_xml_path(str(root / "scorpion" / "scene.xml")); d = mujoco.MjData(m)
feet = [m.body(n).id for n in ("fl_foot", "fr_foot", "rl_foot", "rr_foot")] if m.body("fl_foot") else None
R = 0.0135
for folder in map(pathlib.Path, sys.argv[2:]):
    doc = json.loads((folder / "episodes.json").read_text()); meta = doc["meta"]
    p = dict(np.load(folder / "poses.npz")); g = np.load(folder / "ground.npz")  # dict: an npz unpacks an array again on every access
    h, x0, y0, cell = g["heights"], float(g["x0"]), float(g["y0"]), float(g["cell"])
    names = [m.joint(j).name for j in range(1, m.njnt)]; assert names == meta["joints"]
    groups = {"flat tiles": lambda e: e["piece"] == "flat", "ridges 0-3": lambda e: e["piece"] == "ridges" and e["level"] <= 3,
              "ridges 4-6": lambda e: e["piece"] == "ridges" and 4 <= e["level"] <= 6, "steps up 3-9": lambda e: e["piece"] == "steps_inv" and e["level"] >= 3}
    print("==", folder.name)
    for name, pick in groups.items():
        gaps = []
        for e in doc["episodes"]:
            if not pick(e): continue
            k, n = e["episode"], int(p["length"][e["episode"]])
            for t in range(100, n, 2):
                q = p["root_quat"][t, k]
                d.qpos[:3] = p["root_pos"][t, k]; d.qpos[3:7] = q[[3, 0, 1, 2]] if meta["quat_order"] == "xyzw" else q; d.qpos[7:] = p["joint_pos"][t, k]
                mujoco.mj_kinematics(m, d)
                for f in feet:
                    x, y, z = d.xpos[f]
                    i = min(max(int(round((x - x0) / cell)), 0), h.shape[0] - 1); j = min(max(int(round((y - y0) / cell)), 0), h.shape[1] - 1)
                    gaps.append(z - R - h[i, j])
        if gaps:
            a = np.array(gaps) * 1000
            print(f"  {name:13s} walks {sum(pick(e) for e in doc['episodes']):3d}  underside over ground mm: p50 {np.percentile(a,50):5.1f}  p90 {np.percentile(a,90):5.1f}  p99 {np.percentile(a,99):5.1f}  max {a.max():5.1f}")
