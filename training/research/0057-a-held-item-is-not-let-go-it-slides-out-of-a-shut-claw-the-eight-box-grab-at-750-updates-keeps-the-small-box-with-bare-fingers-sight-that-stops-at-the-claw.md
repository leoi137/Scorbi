# 0057 · A held item is not let go, it slides out of a shut claw; the eight-box grab at 750 updates keeps the small box with bare fingers; sight that stops when the claw is around the item

8 December 2026, 01:31 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 39.5 of 52. Measurements of
`q_grab14a` (0056), the recorded tries looked at, and one probe. `grab_rate_b` (0056) is training and not read.

## Why a held item stops being held

The 64 recorded tries of four runs, with the point between the fingers worked out from the recorded joints by
MuJoCo's kinematics (`grab_look8.py` and `grab_look9.py`, scratch scripts). Each time an item that was 30 mm up and
within 40 mm of that point stops being so, which came first: the claw opening by 0.05 rad, or the item 10 mm
further from the point than it was?

| | `grab_filter_a` (0051) | `grab_prod_a` (0054) | `grab_items_a` (0055) | `grab_rate_a` (0056) |
|---|---|---|---|---|
| Times a held item stopped being held, a robot in 10 s | 0.6 | 1.7 | 2.4 | 2.0 |
| The item left a claw that was still shut | 61% | 62% | 57% | 69% |
| The hold lasted under 0.2 s | 21% | 28% | 42% | 30% |
| **The claw opened first** | 16% | 9% | **1%** | **2%** |
| Of the items that left a shut claw: the hold lasted, median | 1.6 s | 0.7 s | 0.5 s | 0.7 s |
| The item's speed in its last 0.1 s held, median | 0.09 m/s | | 0.18 | 0.17 |
| Body's path in 10 s (the test of 1,024) | 0.16 m | 0.33 | 0.52 | 0.52 |

- **It is not let go.** In the runs on the boxes the claw opens first once or twice in a hundred. The item slides
  out of a claw that is shut and shutting further (-0.07 to -0.11 rad over the hold in `grab_items_a`). That is why a
  price on "letting go" (`grab_keep_a`) bought so little: the policy was charged for something it does not do.
- **It slides the way the world's down is.** In `grab_rate_a` the forearm is level when the item goes and it leaves
  through the open side of the fingers (76% of the times; the rest past the tips); in `grab_filter_a` the forearm
  points down and it leaves past the tips (84%). Every size of box does it, about one a robot in 10 s, the wide ones
  no more than the narrow ones in `grab_rate_a`.
- **It goes with a body that moves.** The runs that lose the item most are the ones whose body walks furthest during
  the try, and those are the runs with wrong sight: 0.16 m with right sight, 0.33 to 0.52 m with it. 0051 measured
  the same on one policy: `grab_filter_a` tested with wrong sight walked three times as far and dropped in 52% of
  tries, not 31%. With right sight `grab_prod_a` drops in 38% of tries, with wrong sight in 45% (0054).

What I think happens, not shown: the policy is told on every step where the item is, also while it holds it, and
with wrong sight that place is 10 mm off the item it has in its claw. It moves the claw to the place, the item and
the place move with the claw, and it never arrives. A camera in the head would not give that reading at all: it
cannot see an item the claw is around.

## Measurements (`q_grab14a`; 1,024 robots, the eight boxes)

| | Picked up | Held still 2 s | First hold | Holds started | Body's turning up to the first hold |
|---|---|---|---|---|---|
| `grab_keep_a`, never trained with a limit, with targets no faster than 3 rad/s | 83.4% | 45.3% | 1.68 s | 1.8 | 1.2 rad/s |
| `grab_rate_a` with the limit at 1.5 rad/s, not the 3 it trained with | 97.3% | 55.5% | 1.91 s | 2.2 | 0.9 rad/s |

`grab_rate_a` at half its limit turns the body at 0.9 rad/s (1.6), with a leg at its torque limit in 18% of robots
(90%), and holds still in 55% of tries (77%). The limit can go lower; the hold is what it costs.

**`grab_items_a` at 750 updates against 3,000**, held still for 2 s:

| | 750: friction drawn | every box at 0.8 | at 1.5 | 3,000: friction drawn | every box at 0.8 | at 1.5 |
|---|---|---|---|---|---|---|
| All eight | 85.0% | 78.2% | 91.7% | 85.4% | 79.2% | 90.2% |
| The 16 mm box | 82.0% | **78.9%** | 93.0% | 57.8% | **41.4%** | 87.5% |
| The worst box | tall, 75.8% | tall, 60.2% | flat, 72.7% | 16 mm | 16 mm | flat, 75.0% |
| Leg motors over the rated torque, share of steps | 7.3% | 8.0% | 6.1% | 19.4% | | |
| Claw's torque while held | 0.15 N m | | | 0.21 | | |

Three tests agree: at 750 updates the small box is held about as well as the others, also with a bare fingertip, and
the legs work less. The total is the same. **The kept grab for the eight boxes with no limit is `grab_items_a` at
750 updates**, not at 3,000 (sha256 of `ckpt_750.pt` to be added with the Drive check). 0055's line for the owner
("soft tips matter most for the smallest items") was drawn from the checkpoint at 3,000 and is weaker than I said:
79% against 93% at 750. Long runs on this task drift after the first few hundred updates, as 0055 saw in the reward.

## The probe: `Scorbi-Grab-Rate-Covered`

`Scorbi-Grab-Rate`, and the item is not seen while it is within 40 mm of the point between the fingers: the policy
keeps its last sighting, in the body's frame (`item_pos_last_seen`). A try's first reading is always a sighting. The
critic still gets the true place. This is the plan's next step for sight in any case; the question added here is
whether taking the reading away during the hold stops the body moving under it.

The policy has no memory: with the sighting frozen it must tell from the claw's own torque and angle that it holds
something. Untrained, it cannot (256 robots, the eight boxes):

| | Its own sight | Sight that stops at the claw, untrained |
|---|---|---|
| `grab_items_a` at 3,000: held still 2 s, fell, body's path | 83.5%, 0, 0.53 m | 36.3%, **16%**, 0.91 m |
| `grab_rate_a`: picked up, held still 2 s, body's path | 99.8%, 76.7%, 0.52 m | 64%, 10.9%, 0.40 m |

Both lean on the reading during the hold; without it `grab_items_a` lunges again at where the item was and falls.

`grab_rate_covered_a`: 1,500 updates from `grab_rate_a` at 1,500, seed 1, action noise starting at 0.2, queue
`q_grab15.sh` from `/workspace/Scorbi_dev`, behind `q_grab14b`. Code commit: this note's. The control is `grab_rate_b`
(the same start and updates, nothing changed). Tested in its own task with 64 tries recorded, and at friction 0.8.

| Prediction, `grab_rate_covered_a` in its own task | How sure |
|---|---|
| Picked up in 95% of tries or more (64% untrained). | 65% |
| Held still for 2 s in 60% of tries or more over the eight boxes (10.9% untrained). | 55% |
| Held still within 5 points of `grab_rate_b`, or better. | 30% |
| The body's path in 10 s is under 0.4 m (0.52 in `grab_rate_a`). | 50% |
| Under 2.5 holds started a robot in 10 s (2.9 in `grab_rate_a`). | 45% |
| Fell in under 1% of tries. | 70% |

What each result leads to:

- It holds within 5 points of the control and the body moves less: what I think happens is supported; every grab
  run from here has this sight, and the long run is this one continued.
- It holds, well short of the control, and the body moves as much: the reading was used and the motion has
  another cause. Then the reading while held becomes the grip point itself, which a robot knows from its own joints.
- Under 60%: without memory the policy cannot do without the reading. The same answer, or a hold flag as an input.

## Hours

39.5 of 52. `grab_rate_b` ends at about 02:12 UTC, `grab_rate_quiet_a` at about 02:55, `grab_rate_covered_a` at about
03:40. Get-up after that, if its task passes its checks; nothing of it is written yet.

## Added, 8 December 01:33 UTC

- `grab_items_a`'s `ckpt_750.pt`: sha256 starts `a15afca9b369f654`.
- `grab_rate_covered_a` is queued (tmux `grab15`), not started: it waits for `q_grab14b`.
