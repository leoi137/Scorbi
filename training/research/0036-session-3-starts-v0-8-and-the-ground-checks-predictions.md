# 0036 · Session 3 starts: v0.8, and the ground checks (predictions)

6 December 2026, 10:12 UTC. Instance 64350780 (RTX 5060 Ti, 16 GB, Isaac Lab 3.0.0 template). Its clock agrees
with the orb's to the second.

## The robot

- Branch `v0.8`, commit `8830333`: `scorpion/` rebuilt from the v0.8 CAD on the instance (`build_model.py` and
  `check_model.py` exit 0). Mass 1,253 g as v0.5. The base's centre of mass moved from x 3.1 mm to x 1.5 mm
  and its height from 16.8 to 17.9 mm. The IMU site moved to (-15, 50, 18.3) mm. Joints, motors, collision
  shapes and the stance are unchanged: the diff of `scorpion.xml` is the base inertial, the IMU site, the
  thigh inertials in the sixth decimal and the sign of a visual quaternion.
- The training model was derived again and the oracle passes on it (`ORACLE EXIT 0`).
- The model has no camera site. The lens pose comes from `cad/body.py` (`CAM_*`) when the grab needs it.

## What is being checked first

Every run so far was on a plane, with MuJoCo-Warp's own collision detection (`use_mujoco_contacts=True`), one
solver step per 5 ms, `njmax` 800 and `nconmax` 250. Nothing in this repo or in the motor comparison's code
(read today: its slopes were a tilted gravity, its steps were CPU MuJoCo) has put a terrain grid into Newton.

`training/tools/check_terrain.py` runs one kind of ground from `scorbi_lab/terrain.py`, one cell size and one
driver for 20 s, on the remote-control task with the disturbances off and every robot told 0.18 m/s forward.
Drivers: zero actions, random actions, and `remote_a` at iteration 5,800 (the checkpoint that passes all 736
tests, sha256 `f9ef4a0e5f55a686…`). `--kind flat` is the same day's plane, for speed and falls.

Isaac Lab 3.0.0 offers two ways to collide with generated ground: as a triangle mesh, or as a height field
that Newton makes from the mesh when every piece asks for it. Its own rough-ground preset uses Newton's
collision pipeline, two solver steps per 5 ms, `njmax` 1,000 and `nconmax` 300. So there are two switches I
have not used before, and each is tried against the setting of the 33 earlier runs.

## Pass lines, written before any of it ran

For each of cells 25, 15 and 10 mm, tiles 2 and 3 m, on 256, 1,024 and 4,096 robots, for each driver:

1. No crash, and no robot with a state that is not a number.
2. No robot's base more than 0.25 m above its tile's origin.
3. No `nefc overflow` or `ncon overflow` line in the log.
4. At least half the robot-steps per second of `--kind flat` with the same robot count.

The ground's true shape (`--kind pit`): the robot starts on the floor of a 20 mm pit and holds its stance.
Pass: mean base height within 1 mm of the same check on the plane. A convex hull would put it 20 mm off or
throw it.

## Predictions

| Prediction | How sure |
|---|---|
| The height-field ground with MuJoCo-Warp's contacts runs at all (no error at start). | 60% |
| If it runs, lines 1 to 3 hold at 15 mm cells on 4,096 robots with zero actions and with `remote_a`. | 75% |
| Random actions overflow `njmax` 800 somewhere on the rough ground: a robot lying on bumps touches at more points than on a plane. | 60% |
| Line 4 holds at 25 mm cells and fails at 10 mm on 4,096 robots. | 50% |
| The mesh ground with MuJoCo-Warp's contacts fails the pit check (it is collided as a convex hull). | 65% |
| `remote_a` on the mixed ground (heights to 20 mm, blocks to 30 mm, slopes to 20°) falls more than 5 times per robot-minute; on the plane it falls less than 0.05 times. | 70% |
| `remote_a` on the mixed ground averages under half of the 0.18 m/s it is told. | 55% |

What would count as wrong about the plan itself: no combination passing lines 1 to 3 at any cell size of 25 mm
or under. Then the ground is built from boxes, as the plan says, and the catalog's fine grid is not used.
