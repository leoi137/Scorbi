# 0065 · Round items are learned in 1,500 updates (held in 96%) and the boxes are lost with them (50%); the get-up with a cost over the rated torque rises every time, in 0.9 s, also with its own parts colliding; four runs

8 December 2026, 09:30 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 47.5 of 52. Results of
`getup_rated_a` and `grab_rate_low_grip_b` (0063) and `grab_round_a` (0064), a test of whether the simulator's switch
for the robot's own parts does anything, and the four runs that fill the hours left. The GPU stood idle from 09:07 to
09:20 UTC: the queue ended nine minutes before the check-in.

## `grab_round_a`: `Scorbi-Grab-Round`, 1,500 updates from `grab_rate_low_grip_a` at 1,500

`check_grab.py`, 1,024 robots, 10 s. EXIT 0. Checkpoint 1,500, sha256 starts `fedd93be77a85286`. In Drive: 80 files,
0 mismatched. Control: its parent, tested on the same items before any training on them (0064).

| Item | Held for 2 s before | Held for 2 s | Held still for 2 s | Dropped | Fell |
|---|---|---|---|---|---|
| Ping-pong ball | 91% | 90% | 90% | 9% | **12.5%** |
| Bouncy ball | 98% | 99% | 99% | 11% | 3% |
| Marble | 80% | 99% | 98% | 30% | 2% |
| AA battery | 3% | **94%** | 77% | 12% | 2% |
| AAA battery | 5% | **96%** | 65% | 16% | 4% |
| End of a glue stick | 90% | 100% | 91% | 8% | 1% |
| Lip balm | 88% | 90% | 78% | 6% | 3% |
| Crayon | 5% | **99%** | 91% | 10% | none |
| All | 57.3% | **95.9%** | 86.2% | 12.7% | 3.5% |

Picked up in 98.7%. Held slow for 2 s 95.7%. With every item at friction 0.8: held for 2 s 95.5%, fell 3.2%. Holds
started 1.3 a robot in 10 s (2.7 on the boxes), the first after 0.88 s, the body's path 0.31 m, the item's underside
48 mm over the floor, the claw at 0.14 N m. No joint over the servo's speed. Every robot has a leg at the torque
limit at some moment (76% on the boxes), and the legs are over the rated torque on 2.3% of the steps.

**The same checkpoint on the eight boxes** (`--task Scorbi-Grab-Rate-Low-Grip`, `test_boxes_last.json`): picked up
99.5%, held for 2 s **49.7%** (96.6% before), held still 36.2% (82.1%), 4.2 holds started a robot, the body's path
1.27 m, fell 2.6%. The 16 mm box is held for 2 s in 13% of tries.

| Prediction (0064) | How sure | Result |
|---|---|---|
| All eight: held for 2 s in 80% of tries or more. | 50% | Held: 95.9%. |
| The AA battery: held for 2 s in half the tries or more. | 50% | Held: 93.8%. |
| The AAA battery: held for 2 s in 40% of tries or more. | 40% | Held: 96.1%. |
| The crayon: held for 2 s in 30% of tries or more. | 35% | Held: 99.2%. |
| Knocked away in under 5% of tries. | 45% | Held: 0.8%. |
| Fell in under 1% of tries. | 55% | Not held: 3.5%, the ping-pong ball 12.5%. |
| On the eight boxes: held still for 2 s in 72% of tries or more. | 50% | Not held: 36.2%. |

I was too unsure of the rods and too sure of the boxes. By 0064's rule: the rods are learned and the boxes lost, so
one network for both needs the scene that holds one item of each kind in every world. Until that is written there are
two grab networks: `grab_rate_low_grip_a` for boxes, `grab_round_a` for round items. What is not known: why a robot
falls with a ping-pong ball in one try of eight. Not looked at.

## `grab_rate_low_grip_b`: 1,500 more updates of the kept slow grab on the boxes

EXIT 0. Checkpoint 1,500, sha256 starts `d04844c9c0a3a2d7`. In Drive: 78 files, 0 mismatched.

| | `grab_rate_low_grip_a` | `grab_rate_low_grip_b` |
|---|---|---|
| Held for 2 s | 96.6% | 96.8% |
| Held still for 2 s | 82.1% | 83.7% |
| The same, every box at friction 0.8 | 72.1% | **77.9%** |
| Dropped at least once | 40% | **50%** |
| The same at friction 0.8 | 25% | 43% |
| First hold, mean | 0.94 s | 1.04 s |
| Robots with a leg at its torque limit at some moment | 76% | 90% |

| Prediction (0063) | How sure | Result |
|---|---|---|
| Held still for 2 s within 2 points of `grab_rate_low_grip_a` either way. | 65% | Held: 1.6 points over, inside what a second test of one checkpoint gives (0063). |
| The same at friction 0.8 in 75% of tries or more. | 30% | Held: 77.9%. |
| The first hold within 0.85 s, mean. | 40% | Not held: 1.04 s. |

It holds better on bare plastic and lets go more often everywhere. Neither is plainly the better; the kept slow grab
for boxes stays `grab_rate_low_grip_a` at 1,500, which is also the parent of the round-item runs.

## `getup_rated_a`: `Scorbi-GetUp-Lie-Rated` from nothing, 1,500 updates

`check_getup.py`, 1,024 robots, 8 s for the policy. EXIT 0. Checkpoint 1,500, sha256 starts `776e24f00839745b`. In
Drive (runs/getup): 76 files, 0 mismatched. Control: `getup_lie_a` (0063), the same without the cost.

| | `getup_lie_a` | `getup_rated_a` |
|---|---|---|
| Stood up: on its back (532), on its side (169), on its feet (323) | every one | every one |
| Standing after the hand-over, from its back, mean | 0.38 s | **0.86 s** |
| A leg motor over the rated torque, share of steps | 1.9% | 1.6% |
| A leg motor at the limit, share of steps | 0.24% | 0.09% |
| The legs' highest torque, share of the limit, mean over robots | 100% | 97% |
| The fastest leg joint, mean over robots | 12.3 rad/s | **9.0 rad/s** (the servo's 9.6) |
| A leg joint over the servo's speed, share of steps | 0.10% | 0.01% |

| Prediction (0063) | How sure | Result |
|---|---|---|
| On its back: stood up in 80% of tries or more. | 60% | Held: every one. |
| A leg motor is over the rated torque on under 1% of the steps. | 50% | Not held: 1.6%. |
| From its back it stands later than 0.5 s after the hand-over, mean. | 60% | Held: 0.86 s. |
| The legs' highest torque is under 90% of the limit, mean over robots. | 30% | Not held: 97%. |

Between two of 0063's rules. It rises as often, twice as slowly and inside the servo's speed, and it still reaches
nearly the model's full torque for a moment. **`getup_rated_a` is the kept get-up**, and what a real HD-1910 gives for
a tenth of a second stays a question for the motors.

**Its own parts.** `getup_look1.py` on its 64 recorded tries: on the way up two of the robot's parts overlap by 3 mm
or more beyond the stance's in 50 tries (all 9 from the back, 41 of 47 from the side), by 7 mm at most, the body and a
thigh in 29. Under 0062's line of 10 mm, and more than `getup_lie_a`'s 2 tries. So the switch was tested:

- **`Scorbi-GetUp-Lie-Rated-Self`** (`getup.py`, new): the same with `self_collision_enabled=True`. In the simulator's
  model the pairs of shapes that may touch go from 304 to 2,720 and MuJoCo's excluded body pairs from 190 to 81
  (`self_check.py`, a scratch script, 16 robots). Six updates from nothing: EXIT 0, 0.48 s an update with 512 robots.
- Every action zero in it: the same numbers as without, to the last robot (30.5% stand; none of 532 from the back).
  Robots held in a pose near the stance do not touch themselves.
- **`getup_rated_a`, never trained with it, tested in it:** every robot stands up, from its back after 0.87 s (0.86).
  Overlaps of 3 mm or more in 3 of its 64 recorded tries, 3 mm at most.

The get-up does not need a leg to pass through the body.

## Four runs

Started at 09:20 UTC, before this note, to end the idle time. What I had seen of them when I wrote the predictions:
the update count of the first.

Queue `q_seed2.sh`, from `/workspace/Scorbi_prod`, code commit `2339f11`:

1. **`getup_rated_b`**: `Scorbi-GetUp-Lie-Rated` from nothing, 1,500 updates, seed 2.
2. **`grab_round_b`**: `Scorbi-Grab-Round`, 1,500 updates from `grab_rate_low_grip_a` at 1,500, seed 2.

Queue `q_last1.sh`, behind it:

3. **`getup_self_a`**: `Scorbi-GetUp-Lie-Rated-Self` from nothing, 1,500 updates, seed 1. From `/workspace/Scorbi_rec`,
   code commit: this note's. Control: `getup_rated_a` tested in the same task (above).
4. **`grab_round_c`**: `Scorbi-Grab-Round`, 1,500 more updates from `grab_round_a` at 1,500, seed 1, action noise
   starting at 0.2. From `/workspace/Scorbi_prod`. Control: `grab_round_a`.

| Prediction | How sure |
|---|---|
| `getup_rated_b`: on its back, stood up in 95% of tries or more (every one with seed 1). | 70% |
| `getup_rated_b`: from its back it stands 0.6 to 1.1 s after the hand-over, mean (0.86 s). | 55% |
| `grab_round_b`: all eight held for 2 s in 90% of tries or more (95.9%). | 70% |
| `grab_round_b`: fell in under 2% of tries (3.5%). | 35% |
| `getup_self_a`: on its back, stood up in 80% of tries or more. | 60% |
| `getup_self_a`: from its back it stands within 1.0 s of the hand-over, mean (0.87 s). | 50% |
| `grab_round_c`: held for 2 s within 2 points of `grab_round_a` either way (95.9%). | 65% |
| `grab_round_c`: fell in under 2% of tries (3.5%). | 35% |

What each result leads to:

- The second seeds agree with the first: the kept get-up and the round-item grab do not hang on a seed. If one does
  not, its claim in the session's summary is marked "one seed of two".
- `getup_self_a` rises as often: it is the kept get-up in place of `getup_rated_a`, being trained on the body that
  exists. If it does not, `getup_rated_a` stays, with its test in the colliding body as its evidence.
- `grab_round_c` falls less: it is the kept round-item grab. If the falls stay, they are not a matter of updates, and
  the recorded tries with the ping-pong ball come first in the next session.

## Hours

47.5 of 52. `getup_rated_b` ends with its test at about 09:39 UTC, `grab_round_b` at about 10:23, `getup_self_a` at
about 10:50, `grab_round_c` at about 11:36. That leaves 2.4 hours under the ceiling of 14:00 UTC.

## Corrections

8 December 2026, 09:30 UTC.

- "What a real HD-1910 gives for a tenth of a second" has a time I did not measure. What is measured: a leg motor of
  `getup_rated_a` is at the model's limit on 0.09% of the steps, which is under 0.01 s a motor in a try on average.
  How long the longest stretch at the limit lasts is not in the test.

## Results of the first three of the four runs (8 December, 10:57 UTC)

All three: EXIT 0 for the training and for the test, 1,024 tries. `grab_round_c` started at about 10:54 UTC.

| Get-up | on its back (532) | on its side (169) | on its feet (323) | from its back, seconds to standing | a leg over the rated torque |
|---|---|---|---|---|---|
| `getup_rated_a` (seed 1, kept) | 100% | 100% | 100% | 0.86 | 1.6% of steps |
| `getup_rated_b` (seed 2) | **29.1%** | 98.2% | 100% | 0.58 (of those that stood) | 0.9% |
| `getup_self_a` (its own parts collide, seed 1) | 99.8% | 99.4% | 100% | 0.58 | 1.4% |

| Round items | held 2 s | held still 2 s | fell | dropped | ping-pong ball fell | body while holding |
|---|---|---|---|---|---|---|
| `grab_round_a` (seed 1, kept) | 95.9% | | 3.5% | | 12.5% | 41 mm |
| `grab_round_b` (seed 2) | 97.1% | 87.9% | 1.4% | 11.6% | 3.9% | 39 mm |

| Prediction | Result |
|---|---|
| `getup_rated_b`: on its back, stood up in 95% or more (70%) | **Wrong**: 29.1%. |
| `getup_rated_b`: from its back, standing 0.6 to 1.1 s after the hand-over (55%) | **Wrong**: 0.58 s, and that of the 29% that stood. |
| `grab_round_b`: held for 2 s in 90% or more (70%) | **Right**: 97.1%. |
| `grab_round_b`: fell in under 2% (35%) | **Right**: 1.4%. |
| `getup_self_a`: on its back, stood up in 80% or more (60%) | **Right**: 99.8%. |
| `getup_self_a`: from its back, standing within 1.0 s (50%) | **Right**: 0.58 s. |

- **The get-up's recipe does not give a get-up every time it is run.** With a second seed, the same task and the same
  1,500 updates leave a robot that rises from its back in 29% of tries. One good seed (0065) was one good seed.
  Why this one fails is not looked at: its recorded tries are in the run.
- **The kept get-up is now `getup_self_a` at 1,500**, as 0065 said it would be if it rose as often: it was trained on
  the body whose own parts collide, which is the body that will be built. It too is one seed.
- **The round-item grab is the same with a second seed**, and falls less. The falls of `grab_round_a` with the
  ping-pong ball (12.5%) are 3.9% here.

## Result of the fourth run, `grab_round_c` (8 December, 13:21 UTC)

EXIT 0 for the training and the test, 1,024 tries. Checkpoint 1,500, sha256 starts `f38d8d168a163fd9`.

| Round items | held 2 s | held still 2 s | fell | dropped | knocked away | ping-pong ball fell | body while holding |
|---|---|---|---|---|---|---|---|
| `grab_round_a` (the parent) | 95.9% | | 3.5% | | 0.8% | 12.5% | 41 mm |
| `grab_round_c` (1,500 more updates) | 97.1% | 88.0% | 2.8% | 12.5% | 1.7% | 12% | 39.9 mm |

| Prediction | Result |
|---|---|
| Held for 2 s within 2 points of `grab_round_a` either way (65%) | **Right**: 1.2 points over. |
| Fell in under 2% (35%) | **Wrong**: 2.8%, and the ping-pong ball as before. |

By 0065's rule: the falls stay, so they are not a matter of updates. The second seed (`grab_round_b`) falls less (1.4%,
the ball 3.9%) on the same recipe, so they may be a matter of the seed. All three lie on their belly while holding; the
round-item grab that matters next is the standing one (0068, 0071).
