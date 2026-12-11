# 0090 · Does paying for an item that does not creep keep it through a turn; predictions

11 December 2026, 05:45 UTC. Instance 64350780. GPU hours of session 2026-12-b: 19.7 of 42. S started 05:47 UTC.

## Why

0089: in a turn an item creeps out of the claw about 1 mm for each radian turned, and drops 10 s or more later.
Every carry so far was paid for the item being kept and seated, which only see the drop. FA was paid for a squeeze,
which is a guess at the means; it bought no turns. This run pays for the end instead and leaves the means to the arm.

## What is new

- `item_still`: while the item is kept, 1.5 a second where its middle is as near the grip point as it was at the
  hand-over, less by e for each 5 mm further. Read from the simulator; the network's inputs do not change (it still
  feels the item only through the claw motor's load, and it sees the turn it is told).
- Task `Scorbi-Carry-Net-Site-Match-Still`. Nothing else differs from X's task (0084).

## Run

**S. `carry_still_siteb_a`**: the frozen walk, 64 arm units, the held states of `grab_site_b`, 2 ms, 1,000 updates,
seed 1. Tested for 10 s and for 20 s as in 0089, next to FB.

| Prediction | How sure |
|---|---|
| S at 20 s: both turns kept 15 points or more above X's 36 / 25. | 35% |
| S's claw torque in its test is 0.12 N m or more without being paid for. | 30% |
| S at 10 s: kept 90% or more (X 87.1%, `carry_arm_site_b` 88.9%, FA 89.5%). | 35% |
| S at 20 s keeps more than `carry_arm_site_b`'s 74.2%. | 45% |

**What would count as wrong.** The reward is taken in training and the 20 s turns lose as many: then the arm has no
means against the creep with this claw and what it feels. What is left is not the carry's: how fast the website turns
with an item in the claw, the grab, or the claw's faces (the built robot gets soft fingers, which this simulator's
hard ones do not stand for).

## Result, 11 December 07:40 UTC

`2026-12-11_05-46-51_carry_still_siteb_a`, 1,000 updates. (Its recorded code commit a2922f5 is 94de455 on the branch:
the same code, amended to correct a time in the notes.) `item_still` read 0.68 at the end of training: taken.

| Carry | Test | Kept | Claw N m | Turn left / right | Forward and turn | Other five commands | Blocks | 140 mm sticks | 120 mm sticks |
|---|---|---|---|---|---|---|---|---|---|
| S `carry_still_siteb_a` | 10 s | 88.7 | 0.096 | 64 / 82 | 85 | 95.8 | 84.8 | 96.9 | 93.8 |
| | 20 s | 73.6 | 0.087 | 19 / 45 | 66 | 91.7 | 67.0 | 89.6 | 79.2 |

| Prediction | How sure | Result |
|---|---|---|
| S at 20 s: both turns 15 points or more above X's 36 / 25. | 35% | **Wrong.** Left 17 under, right 20 over. |
| S's claw torque 0.12 N m or more. | 30% | **Wrong.** 0.09 to 0.10, as X. |
| S at 10 s: 90% or more. | 35% | **Missed, narrowly.** 88.7%. |
| S at 20 s: more than 74.2%. | 45% | **Missed, narrowly.** 73.6%. |

- **The reward is taken and the 20 s turns lose as many**: what this note called wrong. Five carries of four reward
  recipes now keep 70 to 74% at 20 s and 87 to 90% at 10 s on `grab_site_b`'s holds.
- One thing moved: S keeps the 120 mm sticks best of all (93.8% at 10 s, 79.2% at 20 s; the others 78 to 83% and 59
  to 67%) and pays for it in blocks (84.8 and 67.0%). It trades, it does not gain.

**So the turn's losses are not the carry's rewards to mend.** With this claw, this grab and what the arm feels, no
reward tried changes them. What is left, in the order it can be tried: the walk itself (0092 trains two; a turn that
steps more evenly may shake a hold less, though 0088 found the turn no rougher than walking), how fast the website
turns with an item in the claw (0085: a third of the turn's losses for the same angle), the grab's hold, and the
claw's faces. No further carry reward is to be tried on the kept walk; the next carry is trained on the next walk.
