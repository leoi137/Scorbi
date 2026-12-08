# 0064 · Round items: the solver wants one kind of shape in every world, so capsules; the grab trained on boxes holds balls in 80 to 98% and batteries and a crayon in 3 to 5%; one run

8 December 2026, 07:27 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 45.5 of 52. Every item so far is
a box with a square footprint. The plan's household set is mostly round: pens, batteries, balls, a glue stick.

## What the simulator allows

A first set with boxes, balls and cylinders handed out among the robots does not start:
`ValueError: SolverMuJoCo requires homogeneous worlds. Shape types mismatch at position 21`. Newton's MuJoCo solver
wants the same kind of shape at the same place in every world; only its size may differ. So boxes and round items
cannot share a run as one "item" a robot. A scene that holds one item of each kind in every world, with one in front
of the robot and the others put away, would be allowed; it touches every function that reads the item and is not
written.

**`Scorbi-Grab-Round`** (`grab.py`): `Scorbi-Grab-Rate-Low-Grip` with eight capsules in place of the eight boxes, 128
robots each, lying along their own length, turned any way on the floor. A capsule with next to no straight part is a
ball.

| Item | Width | Length | Weight |
|---|---|---|---|
| Ping-pong ball | 40 mm | 42 mm | 2.7 g |
| Bouncy ball | 25 mm | 27 mm | 10 g |
| Marble | 16 mm | 18 mm | 5 g |
| AA battery | 14 mm | 50 mm | 23 g |
| AAA battery | 10.5 mm | 44.5 mm | 11.5 g |
| End of a glue stick | 20 mm | 40 mm | 12 g |
| Lip balm | 16 mm | 67 mm | 10 g |
| Crayon | 8 mm | 90 mm | 5 g |

Sizes and weights are from memory, as the plan's. Nothing stops a ball from rolling but the floor's friction on its
contact. No try starts in the claw. `check_grab.py` and `render.py` take the items from the task
(`grab.item_table`); a box's size is still checked against the model, every item's mass is.

Six updates from nothing with 512 robots: EXIT 0.

## The control: `grab_rate_low_grip_a` at 1,500, which has only ever had boxes

`check_grab.py --task Scorbi-Grab-Round`, 1,024 robots, 10 s. EXIT 0. `/workspace/dev/round_untrained.json`.

| Item | Picked up | Held for 2 s | Held still for 2 s | Dropped | Knocked away |
|---|---|---|---|---|---|
| Ping-pong ball | 98% | 91% | 88% | 18% | 10% |
| Bouncy ball | 98% | 98% | 96% | 7% | 2% |
| Marble | 90% | 80% | 76% | 51% | 13% |
| AA battery | 84% | **3%** | 1% | 66% | 15% |
| AAA battery | 16% | 5% | 3% | 2% | 20% |
| End of a glue stick | 99% | 90% | 78% | 33% | 15% |
| Lip balm | 91% | 88% | 70% | 16% | 5% |
| Crayon | 13% | 5% | none | 1% | 13% |
| All | 73.7% | 57.3% | 51.5% | 24% | 11.3% |

The robot fell in 5.1% of tries (none on the boxes) and its body's path is 0.92 m in 10 s (0.54 m). The first hold
comes after 1.7 s, mean.

Balls and thick rods come with the boxes for nothing. The AA battery is picked up and not kept; the two thin rods
(10.5 and 8 mm) are not picked up. The fingers sit 23 mm apart when parallel.

## The run: `grab_round_a`

`Scorbi-Grab-Round`, 1,500 updates from `grab_rate_low_grip_a` at 1,500, seed 1, action noise starting at 0.2. Queue
`q_grab20.sh`, from `/workspace/Scorbi_prod`, code commit: this note's. Tested in its own task with 64 tries
recorded, with every item at friction 0.8, and on the eight boxes (`--task Scorbi-Grab-Rate-Low-Grip`).

It goes before `grab_rate_low_grip_b` (0063), which I take out of `q_grab19.sh` with `/workspace/skip` and put behind
this run in the same queue, unchanged, with 0063's predictions.

| Prediction, `grab_round_a` at 1,500 | How sure |
|---|---|
| All eight: held for 2 s in 80% of tries or more (57.3% before). | 50% |
| The AA battery: held for 2 s in half the tries or more (3%). | 50% |
| The AAA battery: held for 2 s in 40% of tries or more (5%). | 40% |
| The crayon: held for 2 s in 30% of tries or more (5%). | 35% |
| Knocked away in under 5% of tries (11.3%). | 45% |
| Fell in under 1% of tries (5.1%). | 55% |
| On the eight boxes: held still for 2 s in 72% of tries or more (82.1% before it had round items). | 50% |

What each result leads to:

- The rods are learned and the boxes kept: round items are a matter of updates. The next session's scene holds one
  item of each kind in every world, and the grab is trained on all of them at once.
- The rods are learned and the boxes lost: the same scene, and it is needed before one network can do both.
- The thin rods are not learned: the recorded tries by how the rod was turned. This claw has no wrist: a rod lying
  along the fingers can only be taken by turning the body.

## Hours

45.5 of 52. `getup_rated_a` ends at about 07:38 UTC, `grab_round_a` with its three tests at about 08:25,
`grab_rate_low_grip_b` at about 09:10.
