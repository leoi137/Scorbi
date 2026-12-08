# 0061 · The low carry halves the shaking and keeps the small box, and its 81% is the pass line's 20 mm, not motion; the grip-point sight holds at 80%; the get-up's 100% is a landing from a drop, not a get-up; two grab runs

8 December 2026, 05:25 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 43.4 of 52. Results of
`grab_rate_low_a`, `grab_rate_grip_a` (0060) and `getup_a` (0058), what their recorded tries show, and the two runs
started at 05:22 UTC.

## `grab_rate_low_a`: `Scorbi-Grab-Rate-Low`, 1,500 updates from `grab_rate_b` at 1,500

`check_grab.py`, 1,024 robots, 10 s, the eight boxes, sight 10 mm off. EXIT 0. Checkpoint 1,500, sha256 starts
`72d8e3d3e6241396`. In Drive: 78 files, 0 mismatched. Control: `grab_rate_b` (0059).

| | `grab_rate_b` | `grab_rate_low_a` | `grab_rate_grip_a` |
|---|---|---|---|
| Picked up | every try | every try | every try |
| Held for 2 s | 94.5% | **98.3%** | 92.6% |
| Held still for 2 s (the pass line) | 80.7% | 81.3% | 80.3% |
| The same, every box at friction 0.8 | 71.3% | **77.5%** | 72.8% |
| The 16 mm box, held still for 2 s | 62.5% | **93.8%** | 68.0% |
| Dropped at least once | 44% | 36% | 47% |
| The same at friction 0.8 | 42% | **24%** | 41% |
| Holds started, a robot in 10 s | 2.7 | 2.3 | 2.8 |
| The item's underside over the floor while held | 101 mm | **53 mm** | 90 mm |
| Claw's torque while held | 0.14 N m | 0.14 | **0.27** |
| First hold, mean | 0.78 s | 0.76 s | 0.73 s |
| Body's path in 10 s | 0.44 m | 0.43 m | 0.43 m |
| Fell | 0.1% | none | none |
| Item knocked away | none | none | 2.1% |
| Robots with a leg at its torque limit at some moment | 78% | 85% | 61% |
| Legs over the rated torque, share of steps | 3.2% | 2.7% | 3.0% |
| A joint over the servo's speed | none | none | none |

| Prediction (0060), `grab_rate_low_a` | How sure | Result |
|---|---|---|
| The item's underside while held is under 60 mm over the floor. | 70% | Held: 53 mm. |
| Picked up in 99% of tries or more. | 80% | Held: every try. |
| Under 2.0 holds started a robot in 10 s. | 50% | Not held: 2.3 (2.1 at friction 0.8). |
| Dropped at least once in under 35% of tries. | 40% | Not held, by a point: 35.8%. 24% at friction 0.8. |
| Held still for 2 s in 85% of tries or more. | 40% | Not held: 81.3%. |

By box, held still for 2 s (`grab_rate_b` → `grab_rate_low_a`): 16 mm 4 g 63 → **94**; 20 mm 8 g 93 → 93; 25 mm 20 g
88 → 89; 25 mm 5 g 91 → 76; 25 mm 50 g 89 → 82; 30 mm 15 g 73 → 77; 22 × 22 × 35 mm 75 → 69; 30 × 30 × 18 mm 74 → 70.

**What the pass line hides.** "Held still" is held, the item within 20 mm of the grip point, and the item slower than
0.1 m/s. From the 64 recorded tries of each run (`grab_look11.py`, a scratch script; the grip point by MuJoCo's
kinematics), over every step in which the item is held:

| | `grab_filter_a` (one cube) | `grab_rate_b` | `grab_rate_grip_a` | `grab_rate_low_a` |
|---|---|---|---|---|
| The item at 0.1 m/s or more | 5.2% | 13.0% | 13.0% | **6.1%** |
| The item's speed, mean | 0.024 m/s | 0.037 | 0.046 | **0.025** |
| The body at 0.05 m/s or more | 4.6% | 11.8% | 10.3% | 9.3% |
| The item 20 mm or more from the grip point | 3.2% | 18.6% | 11.2% | 19.8% |
| The same, the 30 × 30 × 18 mm box | | 27% | 2% | 51% |
| The same, the 16 mm box | | 3% | 3% | 0.6% |

The low carry halves the share of the hold in which the item moves, to what the one-cube policy had. What keeps its
pass line at 81% is the 20 mm: the flat box is held half its time with its middle 20 mm or more from the grip point
(the tall box a third), and held, slow, for 2 s. That line was set for a 25 mm cube (0044). For boxes of other sizes
it measures where in the claw the box sits. A second line without it (held, the item slower than 0.1 m/s, for 2 s)
goes into `check_grab.py` next; until the checkpoints are tested with it, "the low carry is the steadier hold" rests
on 64 recorded tries a run.

By 0060's rule: the low carry loses the item less (dropped 44 → 36%, 42 → 24% at friction 0.8; held for 2 s 94.5 →
98.3%) and holds as well by the pass line. The cost goes into every grab run from here.

## `grab_rate_grip_a`: `Scorbi-Grab-Rate-Grip`, 1,500 updates from `grab_rate_b` at 1,500

EXIT 0. Checkpoint 1,500, sha256 starts `f4837ac8e6c4a72a`. In Drive: copying. Its column is in the table above.

| Prediction (0060) | How sure | Result |
|---|---|---|
| Held still for 2 s in 78% of tries or more. | 55% | Held: 80.3% (71.5% untrained). |
| The body's path in 10 s is under 0.5 m. | 50% | Held: 0.43 m (0.66 untrained). |

Within 3 points of `grab_rate_b`: by 0060's rule the grip-point reading is the sight for every grab run from here. What
it changed besides: the claw squeezes twice as hard (0.27 N m, three quarters of the rated torque), and the flat box
sits at the grip point (2% of its held time 20 mm away, 27% before).

## `getup_a`: `Scorbi-GetUp` from nothing, 1,500 updates

`check_getup.py`, 1,024 robots, 8 s. EXIT 0. Checkpoint 1,500, sha256 starts `aa2c807aed07605b`. In Drive (runs/getup):
76 files, 0 mismatched.

| | Robots | Stood up | Stands at the end |
|---|---|---|---|
| Lay on its feet 0.6 s after the drop | 1,017 | every one | every one |
| Lay on its side | 6 | every one | every one |
| Lay on its back | 1 | yes | yes |

Standing 0.34 s after the drop, mean. A leg motor over the rated torque on 1.8% of the steps, at the limit on 0.2%. A
leg joint over the servo's speed on 0.09%.

| Prediction (0058) | How sure | Result |
|---|---|---|
| Lay on its feet: stands at the end in 95% of tries or more. | 70% | Held: every one. |
| Lay on its side: stood up in half the tries or more. | 55% | Held as written (6 of 6), and worth nothing: see below. |
| Lay on its back: stood up in a fifth of the tries or more. | 40% | Held as written (1 of 1), and worth nothing. |
| All: stands at the end in half the tries or more. | 45% | Held: every one. |
| A leg motor is at its torque limit on over 5% of the steps. | 60% | Not held: 0.2%. |
| No robot is lost by the simulator. | 85% | Held. |

**It is not a get-up.** With every action zero 322 robots lay on their side and 496 on their back 0.6 s after the drop
(0058). With the policy 7 do. The 64 recorded tries, by how the robot was turned when it was let go (`getup_look1.py`,
`getup_look2.py`, `getup_look3.py`, scratch scripts):

| Let go | Tries | Body upright within 15 degrees after, median | Longest |
|---|---|---|---|
| On its feet | 8 | 0.17 s | 0.24 s |
| On its side | 47 | 0.40 s | 0.72 s |
| On its back | 9 | 0.38 s | 0.46 s |

- **It turns as it lands.** One try from the back step by step: the first part meets the floor at 0.08 s, and the
  body's up goes from -0.62 to 0.99 between 0.08 s and 0.32 s, with a joint at 14.6 rad/s (the servo's 9.6). The robot
  meets the floor at 1.1 to 1.5 m/s. No recorded robot lies still on its back or side at any time, so whether one
  that does can rise is not tested. That was the plan's question.
- **12 of the 64 start with a part under the floor** (the lowest collision shape's middle as far as 57 mm under it;
  11 of them are thrown upward by 5 mm or more in the first 0.08 s). My drop height, 60 to 120 mm over the standing
  height, does not clear the arm of a robot turned over. Those that start 20 mm clear turn as fast (0.38 to 0.40 s),
  so the throw is not what turns them, but it is in the training.
- **Parts through parts:** in 9 of the 64 tries two of the robot's own parts overlap by 3 mm or more beyond the
  stance's on the way up, in 1 by 10 mm or more, in none of the 9 let go on the back. (The test first found nothing
  at all, legs folded into the body included: MuJoCo's broad phase reads a per-body flag set when the file is
  compiled. Fixed, and checked on legs folded 2.5 rad past their range: 20 mm.)

Three mistakes of mine in the task and its test: the drop does not clear the floor; the policy acts from the first
step, so nothing ever lies; and "how it lay" is read after 0.6 s of the policy. And one in the queue: I put `getup_b`
(3,000 more updates) behind the grab runs before `getup_a` was read (0060). It started at 05:15 UTC and I stopped it
by hand at 05:22, at update 620: 7 minutes of the GPU.

Next for the get-up, not written yet: the robot let go clear of the floor, its motors holding the pose it was let go
in until it lies still, and only then the policy; "how it lay" read at that moment. Its predictions go in the note
that queues it.

## Two runs, started 05:22 UTC (queue `q_grab17.sh`, from `/workspace/Scorbi_dev`, code commit `0fca2fb`)

Each 1,500 updates from `grab_rate_low_a` at 1,500, seed 1, action noise starting at 0.2, tested in its own task with
64 tries recorded and with every box at friction 0.8.

1. **`grab_rate_low_grip_a`** (`Scorbi-Grab-Rate-Low-Grip`, new): the cost on a high carry and the grip-point reading.
2. **`grab_rate_low_b`** (`Scorbi-Grab-Rate-Low`): the same updates without the reading. The control.

| Prediction, each in its own task | How sure |
|---|---|
| `grab_rate_low_grip_a`: held still for 2 s in 78% of tries or more. | 60% |
| `grab_rate_low_grip_a`: held still within 3 points of `grab_rate_low_b`, or better. | 45% |
| `grab_rate_low_grip_a`: the item's underside while held is under 60 mm over the floor. | 80% |
| `grab_rate_low_grip_a`: the 16 mm box held still in 85% of tries or more (94% in `grab_rate_low_a`, 68% in `grab_rate_grip_a`). | 50% |
| `grab_rate_low_grip_a`: the claw's torque while held is under 0.2 N m (0.14 and 0.27). | 50% |
| `grab_rate_low_b`: held still for 2 s in 83% of tries or more (81.3% at 1,500). | 40% |
| `grab_rate_low_b`: dropped at least once in under 33% of tries (35.8%). | 45% |

What each result leads to:

- `grab_rate_low_grip_a` within 3 points of its control: it is the kept slow grab, the only one with a low carry and
  a sight a camera can give. The clip of the 48-hour report is of it, and the hours left for the grab continue it.
- Behind by more: `grab_rate_low_b` is the kept one, and the reading needs more than the grip point (a flag for "the
  claw is around it" as an input, or memory).
- Either way both are tested again with the pass line that leaves out the 20 mm.

## Hours

43.4 of 52. `grab_rate_low_grip_a` ends with its tests at about 06:10 UTC, `grab_rate_low_b` at about 06:58.

## Corrections

8 December 2026, 05:26 UTC.

- "12 of the 64 start with a part under the floor ... 11 of them are thrown upward" is wrong in its second half. 11 of
  the 64 are thrown upward by 5 mm or more in the first 0.08 s, and 4 of those are among the 12. The other 7 start
  with their lowest collision shape's middle 7 to 14 mm over the floor, which for a shape that thick is most likely
  in it too: I count middles, not surfaces. So 12 start in the floor for sure, and 19 at a guess.
- "The robot meets the floor at 1.1 to 1.5 m/s" is not measured. It is what a fall of 60 to 120 mm gives, and a robot
  turned over has less than that under it.
- `grab_rate_grip_a` in Drive: 78 files, 0 mismatched.
