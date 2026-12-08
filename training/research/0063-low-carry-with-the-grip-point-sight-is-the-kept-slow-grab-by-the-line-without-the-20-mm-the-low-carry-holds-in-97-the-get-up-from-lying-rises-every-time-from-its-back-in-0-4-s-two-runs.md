# 0063 · The low carry with the grip-point sight is the kept slow grab; by the line without the 20 mm the low carry holds in 97%; the get-up from lying rises every time, from its back in 0.4 s; two runs

8 December 2026, 07:21 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 45.4 of 52. Results of
`grab_rate_low_grip_a` and `grab_rate_low_b` (0061), the five tests again and `getup_lie_a` (0062), and the two runs
behind them. The GPU stood idle from 07:08 to 07:18 UTC: nothing was queued behind `getup_lie_a`.

## `grab_rate_low_grip_a` and its control `grab_rate_low_b`: 1,500 updates each from `grab_rate_low_a` at 1,500

`check_grab.py`, 1,024 robots, 10 s, the eight boxes, each in its own task. EXIT 0 both. Checkpoints 1,500: sha256
starts `2dd36cb37d684077` (`grab_rate_low_grip_a`) and `fa40aa6c6b3b7095` (`grab_rate_low_b`). In Drive: copying.

| | `grab_rate_low_a` | `grab_rate_low_b` (control) | `grab_rate_low_grip_a` |
|---|---|---|---|
| Picked up | every try | every try | every try |
| Held for 2 s | 98.3% | 97.4% | 96.6% |
| Held still for 2 s | 81.3% | 81.0% | **82.1%** |
| The same, every box at friction 0.8 | 77.5% | 77.1% | **72.1%** |
| The 16 mm box, held still for 2 s | 93.8% | 89.1% | 89.8% |
| Dropped at least once | 36% | 36% | 40% |
| The same at friction 0.8 | 24% | 20% | 25% |
| Holds started, a robot in 10 s | 2.3 | 2.4 | 2.7 |
| The item's underside over the floor while held | 53 mm | 51 mm | 56 mm |
| Claw's torque while held | 0.14 N m | 0.16 | 0.16 |
| First hold, mean | 0.76 s | 0.77 s | **0.94 s** |
| Body's path in 10 s | 0.43 m | 0.41 m | **0.54 m** |
| Fell, item knocked away | none | none | none |
| Robots with a leg at its torque limit at some moment | 85% | 79% | 76% |
| Legs over the rated torque, share of steps | 2.7% | 2.6% | 3.1% |
| A joint over the servo's speed | none | none | none |

| Prediction (0061) | How sure | Result |
|---|---|---|
| `grab_rate_low_grip_a`: held still for 2 s in 78% of tries or more. | 60% | Held: 82.1%. |
| `grab_rate_low_grip_a`: held still within 3 points of `grab_rate_low_b`, or better. | 45% | Held: 1.1 points better. |
| `grab_rate_low_grip_a`: the item's underside while held is under 60 mm over the floor. | 80% | Held: 56 mm. |
| `grab_rate_low_grip_a`: the 16 mm box held still in 85% of tries or more. | 50% | Held: 89.8%. |
| `grab_rate_low_grip_a`: the claw's torque while held is under 0.2 N m. | 50% | Held: 0.16. |
| `grab_rate_low_b`: held still for 2 s in 83% of tries or more. | 40% | Not held: 81.0%. |
| `grab_rate_low_b`: dropped at least once in under 33% of tries. | 45% | Not held: 36.4%. |

By 0061's rule **`grab_rate_low_grip_a` at 1,500 is the kept slow grab**: the only one with a low carry and a sight a
camera can give. What it pays for the sight: 5 points at friction 0.8 (72.1% against 77.1%), a first hold 0.17 s
later, and a body that walks a quarter further. 1,500 more updates of the control changed nothing (81.3 → 81.0%), as
with `grab_rate_b` (0059).

## The five tests again: held and slower than 0.1 m/s for 2 s, no line on where in the claw

Checkpoint 1,500 of each, 1,024 robots, each in its own task (`<run>/scorbi/grab/test_slow_last.json`). EXIT 0 all.

| | Held for 2 s | Held still for 2 s | Held slow for 2 s | The same, the 16 mm box |
|---|---|---|---|---|
| `grab_rate_b` | 93.9% | 79.7% | 91.3% | 71% |
| `grab_rate_grip_a` | 92.6% | 79.9% | 90.9% | 66% |
| `grab_rate_low_a` | 97.9% | 83.0% | **97.0%** | 98% |
| `grab_rate_low_b` | 97.5% | 81.4% | 96.0% | 96% |
| `grab_rate_low_grip_a` | 96.6% | 81.9% | 94.4% | 93% |

| Prediction (0062) | How sure | Result |
|---|---|---|
| `grab_rate_low_a`: held slow for 2 s in 90% of tries or more. | 60% | Held: 97.0%. |
| `grab_rate_low_a` is 5 points or more over `grab_rate_b` by this line. | 55% | Held: 5.7 points. |

The low carry is the steadier hold by 1,024 tries. Two things this test also says:

- A second test of the same checkpoint differs from the first by up to 1.7 points of "held still" (81.3 and 83.0% for
  `grab_rate_low_a`). Differences of 1 or 2 points between runs in these notes are inside that.
- "Held slow for 2 s" is within 1 to 3 points of "held for 2 s" in every run. Nearly every 2 s hold is a slow one; the
  14 to 16 points between "held" and "held still" are the 20 mm.

## `getup_lie_a`: `Scorbi-GetUp-Lie` from nothing, 1,500 updates

`check_getup.py`, 1,024 robots, 8 s for the policy. EXIT 0. Checkpoint 1,500, sha256 starts `058e385b496615a4`. In
Drive (runs/getup): copying. Control: every action zero (0062).

| At the hand-over | Robots | Stood up, zero actions | Stood up, `getup_lie_a` | Standing after, mean |
|---|---|---|---|---|
| On its feet | 323 | 96.3% | every one | 0.04 s |
| On its side | 169 | 1 robot | every one | 0.31 s |
| On its back | 532 | none | **every one** | 0.38 s |

Every robot stands at the end. 84% lay still at the hand-over (the same robots as the control: the hold does not
depend on the policy).

| Prediction (0062) | How sure | Result |
|---|---|---|
| On its feet: stands at the end in 95% of tries or more. | 70% | Held: every one. |
| On its side: stood up in half the tries or more. | 55% | Held: every one. |
| On its back: stood up in a fifth of the tries or more. | 35% | Held: every one. |
| All: stands at the end in half the tries or more. | 45% | Held: every one. |
| A leg motor is over the rated torque on over 5% of the steps. | 50% | Not held: 1.9%. |
| No robot is lost by the simulator. | 85% | Held. |

**Its own parts** (`getup_look1.py` on the 64 recorded tries): two of the robot's parts overlap by 3 mm or more
beyond the stance's on the way up in 2 tries, by 4 mm at most, in none by 10 mm. Under 0062's line (a tenth of the
tries at 10 mm): the get-up does not go through the body.

**What it does and what that costs:** it is upright 0.36 s after it gets the motors (median of the recorded tries from
the back). Every robot has a leg motor at the model's limit of 1.18 N m at some moment, and its fastest leg joint
turns at 12.3 rad/s (the servo's 9.6), on 0.1% of the steps. It is a kick, done with three times the rated torque.
Whether a real HD-1910 gives that for a third of a second is not known here; on a hard flat floor only; and trained
with its parts not colliding.

By 0062's rule: a clip for the owner (rendered: try 6, from its back), and the cost over the rated torque next.

## Two runs

**`getup_rated_a`** (`Scorbi-GetUp-Lie-Rated`, new: GetUp-Lie and a cost on every motor's torque over the rated
0.36 N m, at -5: a motor at the limit costs 3.4 a second). From nothing, 1,500 updates, seed 1. Queue `q_getup2.sh`,
from `/workspace/Scorbi_rec`, code commit `25e23f8`. It started at 07:18 UTC, three minutes before this was written;
I have not looked at its log. Control: `getup_lie_a`.

| Prediction, `getup_rated_a` | How sure |
|---|---|
| On its back: stood up in 80% of tries or more (every one without the cost). | 60% |
| A leg motor is over the rated torque on under 1% of the steps (1.9%). | 50% |
| From its back it stands later than 0.5 s after the hand-over, mean (0.38 s). | 60% |
| The legs' highest torque is under 90% of the limit, mean over robots (100%). | 30% |

- It rises as often with less torque: it is the kept get-up.
- It rises as often with the same torque: the kick is what turns this body over, and the question goes to the
  motors that arrive today: what an HD-1910 gives for a third of a second.
- It no longer rises from its back: the same question, and `getup_lie_a` stays the kept one, marked "needs 3 times
  the rated torque".

**`grab_rate_low_grip_b`** (`Scorbi-Grab-Rate-Low-Grip`): 1,500 more updates from `grab_rate_low_grip_a` at 1,500,
seed 1, action noise starting at 0.2. Queue `q_grab19.sh`, from `/workspace/Scorbi_dev`, code commit `25e23f8`. It is
there so the GPU does not stand idle while the next task is written, and to see whether the 5 points at friction 0.8
are a matter of updates.

| Prediction, `grab_rate_low_grip_b` | How sure |
|---|---|
| Held still for 2 s within 2 points of `grab_rate_low_grip_a` either way (82.1%). | 65% |
| The same at friction 0.8 in 75% of tries or more (72.1%). | 30% |
| The first hold within 0.85 s, mean (0.94 s). | 40% |

The next task, not written yet: items that are not boxes (the plan's cylinders, balls and capsules: pens, batteries,
a ping-pong ball). Every item so far is a box with a square footprint.

## Hours

45.4 of 52. `getup_rated_a` ends with its test at about 07:37 UTC, `grab_rate_low_grip_b` at about 08:22.
