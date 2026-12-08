# 0055 · Trained on the eight boxes the grab holds still in 85% of tries; a price on the body's motion stops the pick-up altogether; a limit on target speed, and a price on letting go

7 December 2026, 23:28 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 37.5 of 52. Results of
`grab_items_a` (0053) and `grab_slow_a` (0054). `grab_soft_a` (0054) is at update 600 of 1,500 and is the next note's.

## `grab_items_a`: `Scorbi-Grab-Items`, 3,000 updates from `grab_prod_a` at 3,000

`check_grab.py`, 1,024 robots (128 a box), 10 s, tries from the floor, wrong sight. EXIT 0, no reward that was not a
number. Checkpoint 3,000, sha256 starts `37cb2a64589912ad`. In Drive: 97 files, 0 mismatched.

Held still for 2 s:

| Box, mm | Weight | `grab_prod_a`, untrained on boxes (0054) | `grab_items_a`, friction drawn | every box at friction 0.8 | at 1.5 | Claw's torque while held (rated 0.36) |
|---|---|---|---|---|---|---|
| 16 x 16 x 16 | 4 g | 5.5% | **57.8%** | 41.4% | 87.5% | 0.03 N m |
| 20 x 20 x 20 | 8 g | 65.6% | 87.5% | 92.2% | 93.8% | 0.08 |
| 25 x 25 x 25 | 20 g | 95.3% | 96.1% | 92.2% | 95.3% | 0.26 |
| 25 x 25 x 25 | 5 g | 96.9% | 93.0% | 83.6% | 96.9% | 0.09 |
| 25 x 25 x 25 | 50 g | 97.7% | 90.6% | 84.4% | 93.0% | **0.41** |
| 30 x 30 x 30 | 15 g | 94.5% | 93.0% | 90.6% | 89.8% | 0.31 |
| 22 x 22 x 35, tall | 10 g | 78.1% | 82.0% | 74.2% | 90.6% | 0.13 |
| 30 x 30 x 18, flat | 30 g | 91.4% | 82.8% | 75.0% | 75.0% | 0.33 |
| **All eight** | | 78.1% | **85.4%** | 79.2% | 90.2% | 0.21 |

Picked up in every try. Fell in none. Dropped to the floor after a hold at least once in 52% of tries (44% before);
first hold at 0.43 s on average; the body's path in 10 s is 0.52 m.

The same test again by the code of 0054 (another draw of the same 1,024 tries) gives 83.5% over the eight; single
boxes move by up to 8 points between the two. With 128 robots a box, differences under about 8 points between boxes
are not findings.

| Prediction (0053), `grab_items_a` in its own task | How sure | Result |
|---|---|---|
| Held still for 2 s in 90% of tries or more over the eight boxes. | 55% | Not held: 85.4%. |
| The 16 mm box: held still for 2 s in 70% of tries or more. | 50% | Not held: 57.8%. |
| The tall box: held still for 2 s in 85% of tries or more. | 50% | Not held: 82.0%. |
| The 25 mm, 20 g cube: held still for 2 s in 90% of tries or more. | 75% | Held: 96.1%. |
| The 50 g cube: the claw's torque while held is 0.36 N m or less. | 50% | Not held: 0.41. |
| Fell in under 0.5% of tries. | 80% | Held: none. |
| `grab_items_b` gains under 2 points on `grab_items_a`. | 55% | Not tested: the run was cancelled (0054). |

- **Training on the boxes helps where it was worst** (the 16 mm box 5.5% to 58%, the 20 mm box 66% to 88%) and the
  total is short of what I predicted. Three of my four predictions on it were too hopeful.
- **The small box is a matter of the fingertip.** At friction 1.5 it is held still in 88% of tries, at 0.8 in 41%.
  For the owner: soft tips matter most for the smallest items.
- **The reward in training peaked at update 750 and fell after** (61.7 at 750, 54.7 at 3,000), while the legs' action
  noise grew to about 0.9 (0.60 in `grab_prod_a`). The checkpoint at 3,000 may not be this run's best. Checkpoints
  750 and 1,500 are tested first in the next queue.
- **It lets go and takes again more than any run before it**: 3.7 holds started a robot in 10 s (the control test of
  0054), 2.3 in the recorded tries (1.7 in `grab_prod_a`, 0.6 in `grab_filter_a`).

## `grab_slow_a`: the price on the body's motion stopped the pick-up

`Scorbi-Grab-Slow`, 1,500 updates from `grab_items_a` at 3,000. EXIT 0. Checkpoint 1,500, sha256 starts
`5e0bcd82aecdc9ea`. In Drive: 78 files, 0 mismatched. Kept as a failure, not as a grab.

| | The control: `grab_items_a`, the code of 0054 | `grab_slow_a` |
|---|---|---|
| Picked up | every try | **none of 1,024** |
| Held still for 2 s, the eight boxes | 83.5% | 0 |
| The item never 5 mm off the floor | 0 | 89% |
| The body's speed and turning up to the first hold | 0.21 m/s, 2.5 rad/s | no hold |
| Holds started, a robot in 10 s | 3.7 | none |
| Leg motors over the rated torque, share of steps | 19.4% | 3.9% |
| Robots with a leg at its torque limit at some moment | every one | none |
| Body's path in 10 s | 0.53 m | 0.03 m |

In the 64 recorded tries the arm comes down in the first second, the body settles 60 mm over the floor, the claw
stays open (0.32 rad) over the item, and nothing moves for nine seconds. The reward for the claw at the item is
earned, the body's motion costs nothing, and the reward in training rose all the way (17 at update 1,500, against 55
before the cost): it settled where 0054 said it might, on a pick-up paid for by standing still. In the first 20
updates the cost was 20 a try against 2 earned by lifting, and the lift went first.

| Prediction (0054), `grab_slow_a` | How sure | Result |
|---|---|---|
| The body's turning up to the first hold is under half the control's. | 55% | No answer: there is no hold. |
| The first hold comes 0.2 s later than the control's or more. | 50% | No answer. |
| Picked up in 95% of tries or more. | 75% | **Not held: none.** |
| Held still for 2 s within 3 points of the control, or better. | 60% | Not held: 0. |
| Starts fewer holds a robot than the control. | 50% | No answer. |

I was 75% sure it would still pick up. The weight was set from one sum (a lunge costs 8, a slow pick-up 2) that
left out what the action noise at the start of a run costs: with noise of 0.2 on fifteen joints the body moves
whatever the policy means, and the cost was ten times the lift's pay from the first update.

`grab_soft_a` is the same task with one more cost and its reward in training follows `grab_slow_a`'s (lifted 0.76,
held 0.37 at update 514). I expect it to pick up nothing. It is left to finish: half an hour, and its predictions
stand as written.

## What follows: a limit, not a price

0054 said: if it stops picking up, price only the speed over a line. I do not do that next. A limit on how fast a
target may move does what the price was for and cannot be paid by standing still, and like the low-pass it is one
line in the real control loop: sent = last sent + clamp(low-passed - last sent, ± rate x 0.02 s).
`SteadyJointPositionActionCfg.max_rate`, in rad/s; the servo turns at 9.6 with no load.

`grab_items_a` at 3,000 updates, never trained with a limit, tested with one (256 robots, the eight boxes):

| | No limit | Targets no faster than 3 rad/s (`Scorbi-Grab-Rate`) | 1.5 rad/s (`Scorbi-Grab-Rate-Half`) |
|---|---|---|---|
| Picked up | every try | 94.9% | 66.4% |
| Held still for 2 s | 83.5% | 47.7% | 17.6% |
| First hold, mean | 0.43 s | 1.65 s | 3.08 s |
| The body's turning up to the first hold, mean | 2.5 rad/s | 1.5 | 0.9 |
| The body's speed up to the first hold, mean | 0.21 m/s | 0.19 | 0.12 |
| Fastest joint speed, legs, arm, claw (mean over robots) | 11.8, 12.0, 10.0 rad/s | 6.9, 3.7, 3.4 | 4.0, 2.4, 1.9 |
| Robots with a leg at its torque limit at some moment | every one | 98% | 71% |
| Leg motors over the rated torque, share of steps | 19.4% | 13.9% | 10.4% |

With the limit at 3 rad/s the untrained policy still picks up in 95% of tries, four times slower, with the body
turning at 60% of the speed and no joint over the servo's speed. The legs still reach their torque limit.

## The next queue (`q_grab13.sh`, from `/workspace/Scorbi_dev`, code commit: this note's; behind `grab_soft_a`)

1. `grab_items_a` at updates 750 and 1,500, tested in `Scorbi-Grab-Items` (`test_items_750.json`, `test_items_1500.json`).
2. **`grab_rate_a`** (`Scorbi-Grab-Rate`): 1,500 updates from `grab_items_a` at 3,000, seed 1, action noise starting at 0.2.
   Tested in its own task with 64 tries recorded, and with every box at friction 0.8.
3. **`grab_keep_a`** (`Scorbi-Grab-Keep`): `Scorbi-Grab-Items` and a price of 5 each time an item that was held up is let
   go (0.4 s of the hold's pay), no limit on the targets. The same start and tests. One change each: the two are
   put together only if both work.

| Prediction, each in its own task, 1,024 robots | How sure |
|---|---|
| `grab_items_a` at 750 holds still in more tries over the eight boxes than at 3,000 (85.4% and 83.5% in two tests). | 45% |
| `grab_rate_a`: picked up in 99% of tries or more (94.9% untrained). | 65% |
| `grab_rate_a`: held still for 2 s in 80% of tries or more over the eight boxes (47.7% untrained; 85.4% with no limit). | 50% |
| `grab_rate_a`: the body's turning up to the first hold stays under 1.8 rad/s (1.5 untrained; 2.5 with no limit). | 70% |
| `grab_rate_a`: the first hold comes at 0.8 s or later on average (1.65 untrained; 0.43 with no limit). | 65% |
| `grab_rate_a`: under 90% of robots have a leg at its torque limit at some moment (98% untrained). | 35% |
| `grab_keep_a`: picked up in 99% of tries or more. | 75% |
| `grab_keep_a`: under 2.5 holds started a robot in 10 s (3.7 now). | 50% |
| `grab_keep_a`: dropped to the floor at least once in under 35% of tries (52% now). | 40% |
| `grab_keep_a`: held still for 2 s in 85% of tries or more over the eight boxes. | 50% |
| `grab_keep_a`: the claw's torque while held is higher than `grab_items_a`'s 0.21 N m. | 60% |

What each result leads to:

- `grab_rate_a` holds in 80% and stays slow: the long run on the grab has the limit; a clip for the owner; then the
  legs' torque, which a limit on targets does not touch.
- It holds and is as fast as before (the policy saturates every target at once): the limit at 1.5 rad/s.
- It loses the hold: the limit on the legs only, the arm and claw free.
- `grab_keep_a` halves the letting go: the price goes into the long run. It stops picking up: as `grab_slow_a`, the
  price is too high against a hold not yet learned; a tenth of it.

## Hours

37.5 of 52. `grab_soft_a` ends with its tests at about 00:05 UTC, the checkpoint tests at 00:10, `grab_rate_a` at
about 01:10, `grab_keep_a` at about 02:10.

## Corrections, 7 December 23:30 UTC

- "In the first 20 updates the cost was 20 a try against 2 earned by lifting": both numbers are the training log's
  reward terms, which are per second of a try, not per try. The ratio is what matters: 11 to 1 at update 20, 23 to 1
  at update 1.
- In the table of the limit on targets, the column with no limit is the 1,024-robot control test of 0054; the two
  columns with a limit are 256 robots each.
- "No joint over the servo's speed" with the limit at 3 rad/s: the numbers are each robot's fastest joint speed,
  averaged over the robots (6.9 rad/s for the legs). Single robots are not looked at.
- `grab_soft_a` was at about update 680 when this was written, not 600.
