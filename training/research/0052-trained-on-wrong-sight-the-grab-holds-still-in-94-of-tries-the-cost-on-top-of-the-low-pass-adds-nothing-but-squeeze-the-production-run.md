# 0052 · Trained on wrong sight the grab holds still in 94% of tries (81% untrained); the cost on top of the low-pass adds nothing but squeeze; the production run

7 December 2026, 19:30 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 33.5. Results of `grab_seen_a`
and `grab_steady_a` (0051, whose predictions were written after the start). The GPU stood idle from 18:41 UTC, when
the queue ended, to the start of the run below: I was not there to queue it.

## Results, tries from the floor, `check_grab.py`, 1,024 robots, 10 s, each in its own task

| | `grab_filter_a` (0051) | the same, wrong sight | `grab_seen_a` | `grab_steady_a` |
|---|---|---|---|---|
| Task | `Scorbi-Grab-Filter` | tested in `Scorbi-Grab-Seen` | `Scorbi-Grab-Seen` | `Scorbi-Grab-Steady` |
| Picked up | every try | 98.3% | every try | every try |
| **Held still for 2 s (the pass line)** | 99.8% | 80.9% | **93.8%** | 100% |
| The same, every cube at friction 0.8 | 99.4% | | 83.9% | 99.9% |
| The same, every cube at friction 1.5 | 99.6% | | 98.4% | 100% |
| In the claw 30 mm up for 2 s | every try | 84.0% | 99.2% | every try |
| Share of the 10 s held still | 89% | 64% | 75% | 91% |
| Dropped to the floor after a hold, at least once | 31% | 52% | 38% | 33% |
| Claw's torque while held (rated 0.36) | 0.22 N m | 0.19 | 0.19 | 0.28 |
| First hold, mean | 0.26 s | 0.31 s | 0.30 s | 0.26 s |
| Fell | 0 | 0.7% | 0.1% | 0 |
| Body's path in 10 s | 0.16 m | 0.48 m | 0.31 m | 0.15 m |
| Robots with the arm at its torque limit at some moment | 93% | 92% | 60% | 95% |
| Leg joints' action noise at the end, mean of 12 | 0.12 to 0.46 | | 0.51 | 0.34 |
| Checkpoint 1,500, sha256 starts | `3d44f5b55812c6f0` | | `c00cc8876819c223` | `b9846120a92239a4` |

Both EXIT 0, 1.5 s an update, no reward that was not a number. The recorded tries are not looked at yet.

- **Wrong sight can be trained for.** A cube seen up to 10 mm off on each axis for the whole try: 81% of holds still
  before training on it, 94% after 1,500 updates. Two thirds of the loss is back. What is not back is at the bare
  finger: 84% at friction 0.8 against 98% at 1.5. The body still walks twice as far as with right sight.
- **The cost on top of the low-pass buys nothing I asked for.** `grab_steady_a` holds still in every try (99.8%
  before), drops as often (33% against 31%) and squeezes harder (0.28 N m against 0.22; 0.30 at friction 1.5, which
  is 82% of the rated torque). By 0051's rule the production task is the low-pass alone.

| Prediction (0051, written after the start) | How sure | Result |
|---|---|---|
| `grab_seen_a`: held still for 2 s in 90% of tries or more (80.9% untrained). | 60% | Held: 93.8%. |
| `grab_seen_a`: picked up in 99% of tries or more. | 65% | Held: every try. |
| `grab_seen_a`: the body's path in 10 s is under 0.3 m (0.48 untrained). | 50% | Not held: 0.31 m. |
| `grab_seen_a`, every cube at friction 0.8: held still for 2 s in 85% of tries or more. | 50% | Not held: 83.9%. |
| `grab_steady_a`: held still for 2 s in 99% of tries or more. | 70% | Held: every try. |
| `grab_steady_a`: dropped at least once in under 20% of tries (31% in `grab_filter_a`). | 45% | Not held: 33%. |
| `grab_steady_a`: the leg joints' noise at the end is under 0.2 on average. | 55% | Not held: 0.34. |
| `grab_steady_a`: the claw's torque while held is 0.22 N m or less. | 50% | Not held: 0.28. |

## The production run

`grab_prod_a`: `Scorbi-Grab-Seen` (the low-pass, friction drawn 0.8 to 1.5, sight 10 mm off with 3 mm of jitter),
3,000 updates from `grab_seen_a` at 1,500, seed 1, action noise starting at 0.2, code commit `9c5855b`, queue
`q_grab10.sh`. Tested in its own task with 64 tries recorded, with every cube at friction 0.8 and at 1.5, and in
`Scorbi-Grab-Filter` (right sight). About 75 minutes of training and 12 of tests.

It is the longest run on the fullest task there is today, not the last word: one cube of 25 mm and 10 g, and sight
that is wrong but never late or missing.

| Prediction, tests of `grab_prod_a` at 3,000 updates | How sure |
|---|---|
| Held still for 2 s in 96% of tries or more, in its own task (93.8% now). | 55% |
| The same with every cube at friction 0.8: 90% or more (83.9% now). | 50% |
| Dropped at least once in under 30% of tries (38% now). | 40% |
| The body's path in 10 s is under 0.25 m (0.31 now). | 45% |
| With right sight (`Scorbi-Grab-Filter`): held still for 2 s in 99% of tries or more. | 70% |
| Fell in under 0.5% of tries. | 80% |

What each result leads to:

- 96% and 90%: this checkpoint is the kept grab, and the hours left go to items of other sizes and weights.
- Friction 0.8 stays under 90%: the bare finger with wrong sight is the weak place; the recorded tries at 0.8 say
  whether it is the approach (claw closes beside the cube) or the hold.
- Worse than `grab_seen_a` anywhere: keep `grab_seen_a`; long runs on this task drift, as the walk did (0042).

## Hours

33.5 of 42 used; the ceiling is 8 December 04:00 UTC. `grab_prod_a` ends at about 21:00 with 7 hours left. The plan
had get-up next. I would spend those hours on the grab instead (items of several sizes and weights, then sight that
comes late), because the owner's requirement is a grab on real household items and one cube is far from that. Get-up
and jump would both be left for the next session. The owner is told before it is dropped.

## Corrections, 7 December 19:25 UTC

- This note was written at about 19:18 UTC, not 19:30, with 33.3 GPU hours used, not 33.5. `grab_prod_a` started at
  19:18:45 UTC; the GPU stood idle for 37 minutes before it.
- The cube of every run so far is 25 mm and 20 g (`ITEM_MASS`), not 10 g as written under "The production run".
