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
