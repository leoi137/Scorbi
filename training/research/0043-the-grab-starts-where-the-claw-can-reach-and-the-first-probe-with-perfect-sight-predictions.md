# 0043 · The grab starts: where the claw can reach, and the first probe with perfect sight (predictions)

6 December 2026, 23:33 UTC. Instance 64350780. GPU hours since 10:00 UTC: 13.6. Written before the run below starts.

## Where the claw can reach (kinematics only, no GPU)

`training/tools/reach_scan.py` places the model at a body height and a nose-down tilt and sweeps the arm's two joints
over their ranges. "Reaches" means the point between the fingers is 8 to 25 mm over the floor, where a small item's
middle is. Distances are ahead of the body's origin; the body's front is at about 0.07 m.

| Body height | Level | Bowed 10° | Bowed 20° | Bowed 30° |
|---|---|---|---|---|
| 72 mm (standing) | no: lowest 42 mm | 0.10 to 0.17 m | 0.07 to 0.22 m | 0.06 to 0.24 m |
| 60 mm | no: lowest 30 mm | 0.08 to 0.19 m | 0.06 to 0.23 m | 0.11 to 0.25 m |
| 50 mm | 0.09 to 0.15 m | 0.07 to 0.21 m | 0.08 to 0.24 m | 0.14 to 0.25 m |
| 40 mm | 0.07 to 0.18 m | 0.07 to 0.22 m | 0.12 to 0.24 m | 0.15 to 0.26 m |

The plan's first fact holds: standing level, the claw cannot reach the floor (the plan said 44 mm; it is 42). A bow
of 10 to 20 degrees or a crouch of 20 to 30 mm is enough. Whether the legs can hold those poses is for training to
find; this table does not say.

## The task, version 0: `Scorbi-Grab` (`scorbi_lab/grab.py`)

- **Robot:** starts standing at its origin on the flat floor of the walk's first task (MuJoCo-Warp's contacts, the
  nominal robot, no disturbances yet).
- **Item:** one cube, 25 mm, 20 g, grip 0.8, 0.11 to 0.18 m ahead of the body's origin and up to 40 mm to either
  side, turned any way.
- **Outputs:** all 15 joints. Legs as in the walk (0.25 rad per unit of action around the stance); arm 1.0 rad per
  unit; claw 0.7 rad per unit around open (0.4 rad), because the stance holds it shut and a shut claw pushes the item away.
- **Policy inputs, 55:** turn rates, the direction of gravity, 15 joint angles and speeds, its last actions, the
  item's position from the body exactly and on every control step, and how hard the claw motor works.
- **Reward per second:** up to 1 for the point between the fingers at the item; up to 6 more for the item off the
  floor between the fingers, full at 30 mm; 4 more while it is held at 30 mm. Costs: changes of action (-0.01),
  torque of all motors squared (-0.02), a fall (-8).
- **Ends:** 8 s; a fall (body on the floor, or tipped 60°); the item knocked 0.35 m away (counted as time up).
- **From nothing.** The walk's networks have 12 outputs and no item input, and standing still is not what they do.

Smoke runs (512 robots, 6 updates, from nothing): the first crashed on Isaac Lab's first reset, which names every
robot with a slice; fixed. The second ran: no overflow lines, 0.4% of episodes ended in a fall, and the reach reward
was 0.003 a second: 1 - tanh(distance / 0.05) is flat at the 0.2 m the claw starts from. Reach now has a far half
(0.15 m) and a close half (0.03 m). I also halved the cost on changes of action (it was 60 times the reach reward).
These two are judgment before any training run, not results.

**No test battery exists for the grab yet.** This probe is read from its training log: the share of time the item
is held, and falls. A do-nothing comparison comes with the battery; with zero actions the item cannot leave the floor.

## `grab_sight_a`: 1,500 updates, 4,096 robots, seed 1

It runs before the two long walk runs of 0042, which wait for it: the grab has never been tried and everything
after it depends on what this shows.

| Prediction, at 1,500 updates (last 100 updates' mean) | How sure |
|---|---|
| It trains at under 1.0 s an update (the flat walk: 0.7 s). | 65% |
| The claw gets to the item: the reach reward is 0.5 a second or more. | 65% |
| The item leaves the floor at all: the lifted reward is 0.3 a second or more (5% of the time fully lifted). | 45% |
| The item is held at 30 mm for a quarter of the time or more: the held reward is 1.0 a second or more. | 25% |
| Under 5% of episodes end in a fall. | 60% |
| No reward that is not a number, and no overflow line. | 85% |

If the reach reward is high and nothing is lifted, the next thing I look at is the claw and the cube themselves
(a scripted squeeze in the simulator), before any change to the reward.
