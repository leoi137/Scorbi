# 0060 · A frozen sighting costs 7 points and the body moves more, not less; from `grab_prod_a` on the held item is swung up to the elbow's limit, and the lost ones are lost on that swing; two probes

8 December 2026, 03:34 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 41.6 of 52. Result of
`grab_rate_covered_a` (0057), two measurements, and what the recorded tries show. `getup_a` (0058) started at 03:32 UTC
and trains at 0.67 s an update; all I have seen of it is its reward at update 82.

## `grab_rate_covered_a`: `Scorbi-Grab-Rate-Covered`, 1,500 updates from `grab_rate_a` at 1,500

`check_grab.py`, 1,024 robots, 10 s, the eight boxes. EXIT 0. Checkpoint 1,500, sha256 starts `947c9f09df2e17ad`.
In Drive: copying. The control is `grab_rate_b` (0059): the same start and updates, the item seen all the time.

| | `grab_rate_b` | `grab_rate_covered_a` | untrained (0057) |
|---|---|---|---|
| Picked up | every try | every try | 64% |
| Held still for 2 s | 80.7% | **73.2%** | 10.9% |
| The same, every box at friction 0.8 | 71.3% | 64.6% | |
| First hold, mean | 0.78 s | 0.96 s | |
| Holds started, a robot in 10 s | 2.7 | 2.9 | |
| Dropped at least once | 44% | 45% | |
| Body's path in 10 s | 0.44 m | **0.62 m** | 0.40 m |
| Fell | 0.1% | 0.3% | |
| Robots with the arm at its torque limit at some moment | 1.7% | 14% | |

| Prediction (0057) | How sure | Result |
|---|---|---|
| Picked up in 95% of tries or more. | 65% | Held: every try. |
| Held still for 2 s in 60% of tries or more. | 55% | Held: 73.2%. |
| Held still within 5 points of `grab_rate_b`, or better. | 30% | Not held: 7.5 points behind. |
| The body's path in 10 s is under 0.4 m. | 50% | Not held: 0.62 m. |
| Under 2.5 holds started a robot in 10 s. | 45% | Not held: 2.9. |
| Fell in under 1% of tries. | 70% | Held: 0.3%. |

A policy with no memory learns to grab with a sighting that stops at the claw, 7 points short, and its body walks
further, not less. What 0057 thought happens (the claw chasing the wrongly seen place of an item it holds) is not
what moves the body. By 0057's rule the reading while the claw is around the item becomes the grip point
(`Scorbi-Grab-Rate-Grip`, 0059).

**How much of the losing is the wrong sight at all:** `grab_rate_b` tested with right sight (`--contacts sight=0`,
new; 512 robots) against the same test with its own wrong sight:

| | Sight 10 mm off | Right sight |
|---|---|---|
| Held still for 2 s | 77.9% | 87.1% |
| Holds started, a robot in 10 s | 2.8 | 2.1 |
| Dropped at least once | 47% | 39% |
| Body's path in 10 s | 0.46 m | 0.32 m |

A quarter of the holds started and 9 points. Three quarters of the losing is there with right sight.

## The held item is swung up until the elbow is at the top of its range

`check_grab.py` has given the held item's height all along and I did not read it:

| | `grab_filter_a` | `grab_seen_a` | `grab_prod_a` | `grab_items_a` | `grab_rate_a` | `grab_rate_b` | `grab_rate_covered_a` |
|---|---|---|---|---|---|---|---|
| The item's underside over the floor while held, mean | 39 mm | 42 mm | **90 mm** | 108 mm | 100 mm | 101 mm | 91 mm |
| Dropped at least once (1,024 tries) | 31% | 38% | 45% | 52% | 52% | 44% | 45% |
| A held item stops being held, a robot in 10 s (64 recorded tries) | 0.6 | | 1.7 | 2.4 | 2.0 | 1.8 | |
| Holds of 0.3 s or more lost from a shut claw, recorded | 24 | | 60 | 64 | 67 | 56 | |
| Of those: the grip point rose 10 mm or more during the hold | 42% | | 97% | 100% | 100% | 100% | |
| Of those: the elbow's change over the hold, median | +0.21 rad | | +0.71 | +0.75 | +0.71 | +0.70 | |
| Of those: the hold lasted, median | 1.6 s | | 0.9 s | 0.8 s | 0.8 s | 0.7 s | |

(`grab_look10.py`, a scratch script: the grip point from the recorded joints by MuJoCo's kinematics.)

The pick-up is needed to 30 mm. From `grab_prod_a` on the policy does not stop there: the elbow goes on from -0.9 rad
to 0, the top of its range, with the shoulder at the bottom of its own (-0.09), and the item ends 100 mm and more over
the floor at the end of a level arm, the body crouched 20 mm under it. The swing takes about half a second at 0.2 m/s.
In the recorded tries of `grab_rate_b` looked at step by step the item comes out of the fingers' open side near the
top of the swing (two of three), or rides it and is then held without moving for 3.5 s (the third).

What this is and is not: every hold in these runs has the swing, kept or lost, so "all the lost ones were on it"
is not by itself a cause. What points at it is the time (the lost holds last a median of 0.7 s, the swing half a
second) and the runs: the two that carry at 40 mm lose a third as often. Why the policy swings up is not shown. My
guess: with both arm joints against the ends of their ranges the arm cannot be moved by the action noise in one
direction, and a still hold is what is paid.

## Three runs behind `getup_a` (queue `q_grab16.sh`, from `/workspace/Scorbi_rec`, code commit: this note's)

Each grab probe 1,500 updates from `grab_rate_b` at 1,500, seed 1, action noise starting at 0.2, tested in its own
task with 64 tries recorded and with every box at friction 0.8. The control is `grab_rate_b`, whose further 1,500
updates from `grab_rate_a` gave 4 points or none (0059).

1. **`grab_rate_low_a`** (`Scorbi-Grab-Rate-Low`): `Scorbi-Grab-Rate` and a cost on the item's height over 60 mm above
   where it rests, at -100 a metre: 5.8 a second at the 118 mm of `grab_rate_b`, half of what the hold pays, nothing
   at 60 mm. It cannot be paid by not picking up: that loses the hold's 12.
2. **`grab_rate_grip_a`** (`Scorbi-Grab-Rate-Grip`): the reading of the grip point while the claw is around the item.
3. **`getup_b`**: `Scorbi-GetUp`, 3,000 more updates from `getup_a` at 1,500 (0058's answer to "from its side and not
   from its back"). It is queued before `getup_a` is read so that the GPU does not stand idle; it is cancelled
   (`/workspace/skip/getup_b`) at the 05:16 check-in if `getup_a` says otherwise.

| Prediction, each in its own task | How sure |
|---|---|
| `grab_rate_low_a`: the item's underside while held is under 60 mm over the floor (101 mm now). | 70% |
| `grab_rate_low_a`: picked up in 99% of tries or more. | 80% |
| `grab_rate_low_a`: under 2.0 holds started a robot in 10 s (2.7 now). | 50% |
| `grab_rate_low_a`: dropped at least once in under 35% of tries (44% now). | 40% |
| `grab_rate_low_a`: held still for 2 s in 85% of tries or more (80.7% now). | 40% |
| `grab_rate_grip_a`: held still for 2 s in 78% of tries or more (71.5% untrained; 80.7% with the item always seen). | 55% |
| `grab_rate_grip_a`: the body's path in 10 s is under 0.5 m (0.66 untrained). | 50% |
| `getup_b`: stands at the end in 5 points more of the tries than `getup_a`, or more. | 50% |

What each result leads to:

- The low carry loses the item less and holds as well: the swing was the losing. The cost goes into every grab run,
  and the kept slow grab is this one. A clip for the owner.
- It carries low and loses as much: the swing was not it. Then the claw itself: the hand test of 0046 again, on the
  eight boxes, with the forearm level and pointing down.
- It still carries high: the cost is too small against whatever the swing earns; find what that is before raising it.
- The grip reading holds within 3 points of `grab_rate_b`: it is the sight for every grab run from here, since the
  real camera cannot see into the claw. Short of that: a hold flag as an input, or memory.

## Hours

41.6 of 52. `getup_a` ends with its test at about 03:53 UTC, `grab_rate_low_a` at about 04:36, `grab_rate_grip_a` at
about 05:19, `getup_b` at about 05:55.
