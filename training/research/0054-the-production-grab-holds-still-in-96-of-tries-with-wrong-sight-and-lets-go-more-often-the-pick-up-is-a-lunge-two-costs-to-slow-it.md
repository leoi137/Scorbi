# 0054 · The production grab holds still in 96% of tries with wrong sight, and lets go more often; the pick-up is a lunge, and two costs to slow it

7 December 2026, 21:22 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 35.4. Result of `grab_prod_a`
(0052). `grab_items_a` (0053) is training and not read. At 20:20 UTC the owner allowed 10 to 15 hours past the first
42: the ceiling is now 52 hours, 8 December 14:00 UTC. He watched the grab clip and finds it very shaky.

## `grab_prod_a`: `Scorbi-Grab-Seen`, 3,000 updates from `grab_seen_a` at 1,500

`check_grab.py`, 1,024 robots, 10 s, tries from the floor. EXIT 0, no reward that was not a number. Checkpoint 3,000,
sha256 starts `3bca5e98038d4a57`. In Drive: 99 files, 0 mismatched.

| | `grab_seen_a` (0052) | `grab_prod_a` | the same, right sight |
|---|---|---|---|
| Picked up | every try | every try | every try |
| **Held still for 2 s** | 93.8% | **96.5%** | 98.6% |
| The same, every cube at friction 0.8 | 83.9% | **96.1%** | |
| The same, every cube at friction 1.5 | 98.4% | 97.6% | |
| Share of the 10 s held still | 75% | 79% | 85% |
| Dropped to the floor after a hold, at least once | 38% | **45%** | 38% |
| Claw's torque while held (rated 0.36) | 0.19 N m | **0.28** | 0.29 |
| First hold, mean | 0.30 s | 0.32 s | 0.30 s |
| Fell | 0.1% | 0 | 0 |
| Body's path in 10 s | 0.31 m | 0.33 m | 0.22 m |
| Robots with the arm at its torque limit at some moment | 60% | 28% | 24% |
| Robots with a leg at its torque limit at some moment | 98% | 99% | 99% |
| Leg joints' action noise at the end, mean of 12 | 0.51 | 0.60 | |

| Prediction (0052) | How sure | Result |
|---|---|---|
| Held still for 2 s in 96% of tries or more, in its own task. | 55% | Held: 96.5%. |
| The same with every cube at friction 0.8: 90% or more. | 50% | Held: 96.1%. |
| Dropped at least once in under 30% of tries (38% before). | 40% | Not held: 45%, more than before. |
| The body's path in 10 s is under 0.25 m. | 45% | Not held: 0.33 m. |
| With right sight: held still for 2 s in 99% of tries or more. | 70% | Not held: 98.6%. |
| Fell in under 0.5% of tries. | 80% | Held: none. |

By 0052's rule this is the kept grab for the one cube: the bare finger with wrong sight went from 84% to 96%. It paid
for it. It lets go and takes again more often, squeezes harder (0.28 N m, 78% of the rated torque) and stands lower
while it holds (base 44 to 55 mm over the floor in the recorded tries, 55 to 60 in `grab_filter_a`).

**And it carries over to other boxes worse than its parent** (`Scorbi-Grab-Items`, 128 robots a box, never trained on):

| Box, mm | Weight | Held still 2 s: `grab_seen_a` (0053) | `grab_prod_a` | Claw's torque while held, `grab_prod_a` |
|---|---|---|---|---|
| 16 x 16 x 16 | 4 g | 33.6% | **5.5%** | 0.03 N m |
| 20 x 20 x 20 | 8 g | 81.3% | 65.6% | 0.08 |
| 25 x 25 x 25 | 20 g | 93.0% | 95.3% | 0.28 |
| 25 x 25 x 25 | 5 g | 90.6% | 96.9% | 0.09 |
| 25 x 25 x 25 | 50 g | 93.0% | 97.7% | **0.47** |
| 30 x 30 x 30 | 15 g | 89.1% | 94.5% | 0.34 |
| 22 x 22 x 35, tall | 10 g | 65.6% | 78.1% | 0.15 |
| 30 x 30 x 18, flat | 30 g | 88.3% | 91.4% | **0.46** |
| All eight | | 79.3% | 78.1% | |

Longer on one cube made it better at that cube's width and worse on smaller ones. `grab_items_a` starts from this
checkpoint, as 0053 said it would whatever the result.

## What is shaky

The 64 recorded tries of three runs, from `poses.npz` (`grab_look6.py`, a scratch script; speeds from the recorded
poses at 50 Hz; "the pick-up" is every step up to 0.1 s after the cube is first 30 mm up):

| | `grab_hand_a` (0048) | `grab_filter_a` (0051) | `grab_prod_a` |
|---|---|---|---|
| The cube is first 30 mm up at, median | 0.22 s | 0.24 s | 0.28 s |
| The pick-up: the body's speed, median | 0.25 m/s | 0.22 | 0.19 |
| The pick-up: the body's turning, median and 95th | 2.4 and 4.1 rad/s | 2.1 and 3.7 | 2.4 and 4.0 |
| The pick-up: leg joints' speed, 95th and fastest (the servo gives 9.6) | 9.0 and 15.3 rad/s | 8.2 and 15.0 | 9.4 and 14.0 |
| Held up: the body's speed, median and 95th | 0.044 and 0.128 m/s | 0.000 and 0.046 | 0.001 and 0.108 |
| Held up: the body's vertical speed reverses, share of steps | 41% | 1% | 2% |
| Held up: lets go and takes again, a robot in 10 s | 1.4 | 0.6 | 1.7 |

- **The tremble of the first clips is gone** (41% to 1%, 0051).
- **The pick-up is a lunge and always was.** The body turns at 2.4 rad/s, 140 degrees a second, and has the cube up
  in a quarter of a second, with a leg motor at its limit in 99% of tries. Nothing prices the body's motion: the
  costs are torque at -0.02, joints over 90% of the servo's speed at -0.1, the fall. The cost of `Scorbi-Grab-Calm`
  (0049) counted only while the cube was held.
- **Letting go and taking again** is the other thing an eye sees, and `grab_prod_a` does it three times as often as
  `grab_filter_a`. Not addressed by the probes below; they measure it.

## Two probes, each from `grab_items_a` at 3,000 updates

Code commit: this note's. Queue `q_grab12.sh` from `/workspace/Scorbi_rec`, behind `q_grab11`. `grab_items_b` (0053)
is cancelled to make room; its prediction is not tested. Each probe 1,500 updates, seed 1, action noise starting at
0.2, tested in its own task and with every box at friction 0.8.

- **`grab_slow_a`** (`Scorbi-Grab-Slow`): `Scorbi-Grab-Items` and a cost at every step on the body's motion, speed
  squared plus turning as the speed of a point 0.15 m out, at -200. The lunge above costs about 8; a pick-up that
  takes a second about 2; three quarters of a second of hold not earned about 9. Standing still costs nothing.
- **`grab_soft_a`** (`Scorbi-Grab-Soft`): the same and a cost on the legs' and the arm's torque over the servo's rated
  0.36 N m, squared, at -5: a motor at its limit costs 3.4 a second.

`check_grab.py` now also gives the body's speed and turning up to the first hold, how many holds a robot starts, and
the share of steps the leg motors are over the rated torque. The control is `grab_items_a` tested by this code before
the probes start (`test_pickup_last.json`). On `grab_prod_a` with the eight boxes (256 robots) these are: body
0.20 m/s and 2.5 rad/s up to the first hold, 3.2 holds started a robot, legs over the rated torque on 11.8% of steps.

| Prediction, each in its own task against the control | How sure |
|---|---|
| `grab_slow_a`: the body's turning up to the first hold is under half the control's. | 55% |
| `grab_slow_a`: the first hold comes 0.2 s later than the control's or more. | 50% |
| `grab_slow_a`: picked up in 95% of tries or more. | 75% |
| `grab_slow_a`: held still for 2 s within 3 points of the control over the eight boxes, or better. | 60% |
| `grab_slow_a`: starts fewer holds a robot than the control. | 50% |
| `grab_soft_a`: the legs are over the rated torque on under half the share of steps of the control. | 60% |
| `grab_soft_a`: under half the robots have a leg at its torque limit at some moment (99% now). | 45% |
| `grab_soft_a`: held still for 2 s within 3 points of `grab_slow_a`. | 55% |

What each result leads to:

- The turning halves and the hold is kept: the long run on the grab is this task; a clip for the owner.
- It does not slow: the weight is too small against the hold's pay, or the reach reward pulls; raise it tenfold once.
- It stops picking up: the cost is paid by standing still. Then price only speed over a line (0.5 rad/s), not all of it.
- After these, the letting go, which no cost here touches.

## Hours

35.4 of 52. `grab_items_a` ends at about 22:15 UTC, the control and `grab_slow_a` at about 23:00, `grab_soft_a` at
about 23:45.
