"""Where can the claw reach the floor? Kinematics only (Block 0, reach). python reach_scan.py <scorbi checkout>
For a base height and a nose-down pitch, the arm's two joints are scanned over their ranges; printed: the lowest the grip
site gets, and how far ahead of the base's origin it is while 8 to 25 mm over the floor (where a small item's middle is)."""
import math, pathlib, sys
import mujoco, numpy as np
root = pathlib.Path(sys.argv[1])
m = mujoco.MjModel.from_xml_path(str(root / "scorpion" / "scene.xml")); d = mujoco.MjData(m)
mujoco.mj_resetDataKeyframe(m, d, 0) if m.nkey else None
names = [m.joint(j).name for j in range(1, m.njnt)]
sh, el = 7 + names.index("arm_shoulder"), 7 + names.index("arm_elbow")
site = m.site("grip").id
base = m.body("base").id
front = max(float(m.geom_pos[g][0] + m.geom_size[g][0]) for g in range(m.ngeom) if m.geom_bodyid[g] == base and m.geom_contype[g])
print("base collision front x (rough): %.3f m; stand height %.4f" % (front, d.qpos[2]))
rs, re = m.jnt_range[m.joint("arm_shoulder").id], m.jnt_range[m.joint("arm_elbow").id]
stand = d.qpos.copy()
for h in (0.0717, 0.060, 0.050, 0.040):
    for pitch in (0, 10, 20, 30):
        t = math.radians(pitch); best, xs, ys = 9.0, [], []
        for a in np.linspace(rs[0], rs[1], 60):
            for b in np.linspace(re[0], re[1], 60):
                d.qpos[:] = stand; d.qpos[:3] = (0, 0, h); d.qpos[3:7] = (math.cos(t / 2), 0, math.sin(t / 2), 0); d.qpos[sh], d.qpos[el] = a, b
                mujoco.mj_kinematics(m, d)
                x, y, z = d.site_xpos[site]
                best = min(best, z)
                if 0.008 <= z <= 0.025: xs.append(x); ys.append(y)
        print("height %2.0f mm pitch %2d deg: lowest grip %5.1f mm; reaches 8-25 mm over the floor at x %s" % (h * 1000, pitch, best * 1000, ("%.3f to %.3f m" % (min(xs), max(xs))) if xs else "nowhere"))
