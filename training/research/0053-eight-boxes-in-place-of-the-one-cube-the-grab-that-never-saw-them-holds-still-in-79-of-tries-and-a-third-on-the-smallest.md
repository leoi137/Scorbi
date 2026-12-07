# 0053 · Eight boxes in place of the one cube: the grab that never saw them holds still in 79% of tries, and in a third on the smallest

7 December 2026, 19:26 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 33.5. Written while
`grab_prod_a` (0052) trains; nothing of that run is read yet.

## The task

`Scorbi-Grab-Items`: `Scorbi-Grab-Seen` with one of eight boxes for each robot in place of the 25 mm, 20 g cube
(`ITEMS` in `grab.py`; Isaac Lab's `MultiAssetSpawnerCfg`, handed out in equal blocks of robots). The policy's inputs
are unchanged: it is not told which box it has. Tries that start in the claw are for the 25 mm cubes only; the pose
is theirs. The sizes and weights are stand-ins I chose, not measured household items: boxes with a square footprint,
because the claw has no wrist to line up with a long item.

Checked on the GPU: the sizes and masses in the simulator's model are the table's (`check_grab.py` stops if not),
a 6-update training run exits 0, no contact-overflow line in a 1,024-robot test. `check_grab.py` now gives each
result by item and records tries spread over the items; `render.py` draws each try's own box.

## The control: `grab_seen_a` at 1,500 updates (0052), which has only ever had the cube

`check_grab.py`, 1,024 robots (128 an item), 10 s, tries from the floor, friction drawn 0.8 to 1.5, wrong sight.

| Box, mm | Weight | Picked up | In the claw 2 s | **Held still 2 s** | Dropped at least once | Claw's torque while held (rated 0.36) |
|---|---|---|---|---|---|---|
| 16 x 16 x 16 | 4 g | 90.6% | 36.7% | **33.6%** | 33% | 0.02 N m |
| 20 x 20 x 20 | 8 g | every try | 88.3% | 81.3% | 58% | 0.05 |
| 25 x 25 x 25 | 20 g (the trained one) | every try | every try | 93.0% | 34% | 0.19 |
| 25 x 25 x 25 | 5 g | 99.2% | 98.4% | 90.6% | 41% | 0.05 |
| 25 x 25 x 25 | 50 g | every try | 99.2% | 93.0% | 38% | **0.38** |
| 30 x 30 x 30 | 15 g | every try | 96.9% | 89.1% | 48% | 0.24 |
| 22 x 22 x 35, tall | 10 g | 98.4% | 78.1% | 65.6% | 27% | 0.08 |
| 30 x 30 x 18, flat | 30 g | every try | 95.3% | 88.3% | 46% | **0.40** |
| All eight | | 98.5% | 86.6% | **79.3%** | 41% | |

Fell 0.1%. The body's path in 10 s is 0.57 m (0.31 with the cube alone).

- The grab carries over to boxes near the cube's size, at any of these weights, with 88 to 93% of holds still.
- **Small and tall are what it cannot do**: a third of holds on the 16 mm box, two thirds on the tall one.
- **Weight shows in the squeeze, not in the hold**: the 50 g cube and the 30 g flat box are held, with the claw's
  motor over its rated torque (0.38 and 0.40 N m). The cost on that torque was learned on 20 g.

## The runs, queued behind `grab_prod_a` (queue `q_grab11.sh`, from `/workspace/Scorbi_dev`)

1. `grab_prod_a` at 3,000 updates tested in `Scorbi-Grab-Items`: the control the next run is compared with.
2. `grab_items_a`: `Scorbi-Grab-Items`, 3,000 updates from `grab_prod_a` at 3,000 whatever its result, seed 1, action
   noise starting at 0.2. Tested in its own task with 64 tries recorded (8 an item), and with every box at friction
   0.8 and at 1.5.
3. `grab_items_b`: 3,000 more from `grab_items_a`, the same tests. It is there so the GPU does not stand idle
   between check-ins; it is cancelled (`/workspace/skip/grab_items_b`) if `grab_items_a` says another run is worth more.

| Prediction, `grab_items_a` at 3,000 updates, its own task | How sure |
|---|---|
| Held still for 2 s in 90% of tries or more over the eight boxes (79.3% in the control above). | 55% |
| The 16 mm box: held still for 2 s in 70% of tries or more (33.6%). | 50% |
| The tall box: held still for 2 s in 85% of tries or more (65.6%). | 50% |
| The 25 mm, 20 g cube: held still for 2 s in 90% of tries or more (93.0%). | 75% |
| The 50 g cube: the claw's torque while held is 0.36 N m or less (0.38). | 50% |
| Fell in under 0.5% of tries. | 80% |
| `grab_items_b` gains under 2 points on `grab_items_a` over the eight boxes. | 55% |

What each result leads to:

- 90% over the eight and no box under 70%: the next step is sight as a camera gives it, late and missing behind the arm.
- The 16 mm box stays low: the recorded tries say whether the claw closes far enough on it. If it does not, that is
  the claw's shape and a note for the owner, not a training matter.
- The heavy boxes stay over the rated torque: the cost on it is too small against the reward for the hold; weigh it
  by how far over, or accept that 50 g is a short hold on this servo.

## Hours

`grab_prod_a` ends at about 20:55 UTC with its tests, `grab_items_a` at about 22:25, `grab_items_b` at about 23:55,
which leaves 4 hours to the ceiling of 8 December 04:00 UTC. Get-up and jump are left for the next session (0052).
