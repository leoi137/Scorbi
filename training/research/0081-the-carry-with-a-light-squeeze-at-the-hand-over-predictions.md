# 0081 · The carry with a light squeeze at the hand-over; predictions

10 December 2026, 16:25 UTC. Instance 64350780. GPU hours of session 2026-12-b: 6.3 of 42.

## Why

**The website's test of the carry's interface (website thread, about 16:15 UTC).** A stand-in of 0079's shape (the
frozen walk, an arm branch of zeros, so the arm action is 0), carrying what `grab_site_b` grabbed, 32 grabs an item:

| Claw during the carry | Block | Pen | Pencil |
|---|---|---|---|
| 0.11 rad past its angle at the hand-over (0075's `SQUEEZE`) | 27 of 32 | 15 of 29 | 5 of 29 |
| At its angle at the hand-over | 25 of 32 | 22 of 29 | 16 of 29 |
| At the grab's last target, about 0.02 rad past its angle | 27 of 32 | 25 of 30 | 22 of 30 |

0.11 rad came from the cube tests (0069). On a 9 N m/rad servo it asks 1 N m, of a claw that holds the pen with
0.03 N m and the pencil with 0.015 (0074).

**`carry_arm_site_a` (0079) so far, from its training log.** From update 69 to update 552 the share of ended tries
that ended with the item lost stays at 0.65 to 0.70, and a try lasts 6 to 7 s of its 20. It is not learning to keep
more. `carry_gate_site_b`, which walks at half speed, is at 0.53. The arm can undo the squeeze (0.25 rad a unit of
action) and in 550 updates has not.

## The one change: task `Scorbi-Carry-Net-Site-Light`

`Scorbi-Carry-Net-Site` with the arm term's `squeeze` at 0.02 rad. The frozen walk and the arm's 64 units a layer are
0079's. `check_carry.py` now writes the arm term's own `squeeze` and `lift` for a carry network (it wrote the
argument's 0.11, which a carry network does not use).

## Runs

- **M. `carry_light_site_a`:** `Scorbi-Carry-Net-Site-Light`, held states of `grab_site_a`, 1,500 updates, seed 1, on
  lane 2 when `carry_gate_site_b` and its test end. Then its test. Not tried for 5 updates first: the GPU's memory is
  full, and the change is one number.
- **K. `carry_arm_a`** (0079, boxes, squeeze 0.11) moves behind it on the same lane.
- `carry_arm_site_b` (0079, seed 2) stays queued behind `carry_arm_site_a`; at the next check-in it is stopped if M's
  first hundred updates lose clearly fewer items.

| Prediction | How sure |
|---|---|
| M's training log, updates 70 to 150: under 0.55 of ended tries end with the item lost (`carry_arm_site_a`: 0.65 to 0.70). | 55% |
| M's test: 80% or more of the speed told on every command. | 85% |
| M's test: kept for the 10 s in 70% or more over all items. | 50% |
| M's test: the pen and the pencil each kept in 80% or more. | 35% |
| M keeps the heavy boxes (50 g, 30 g) worse than `carry_arm_site_a` does. | 55% |

**What would count as wrong.** M loses as many as `carry_arm_site_a`: in this simulator the squeeze is not what
loses the item, and what is left is the legs' first move from the grab's stance to the walk's (the body comes down
20 to 30 mm at once). Then the next run blends the leg targets over the first half second, which the website can do
as well. M keeps the sticks and loses the boxes: the squeeze has to depend on the item, which the claw motor's
effort at the hand-over can tell.

## Added 17:40 UTC, before M's test: a second seed on the lane the sit leaves

- M's training log, updates 70 to 150: 0.70 to 0.72 of ended tries end with the item lost; at update 978 still 0.70
  (`carry_arm_site_a` ended at 0.59 to 0.60). **Prediction 1: wrong.** In training the light squeeze loses no fewer.
- `carry_arm_site_a`'s test is in (0079): it walks as told and keeps 70%, the boxes and the block 81 to 95%, the pen
  48 to 61%, the pencil 14 to 25%. The sticks are what is lost, as on the website.
- **N. `carry_light_site_b`:** M with seed 2, on the third lane when `sit_soon_a` and its test end (about 17:45 UTC).
  The two gated seeds differed by 12 points (90% and 78%), so one seed does not settle M against J.
  Prediction: N's kept is within 8 points of M's (65%).

