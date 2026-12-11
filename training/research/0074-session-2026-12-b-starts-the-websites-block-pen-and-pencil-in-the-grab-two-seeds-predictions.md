# 0074 · Session 2026-12-b starts: the website's block, pen and pencil in the grab, two seeds; predictions

10 December 2026, 10:08 UTC. Instance 64350780 (the last session's, never stopped; nothing to set up). GPU hours of
this session, counted from 10:05 UTC: 0.1 of 42.

## Why

The owner's goal for this session: the networks run in the website's simulator (myautonomylab.com), where a visitor
walks the robot to a block, a pen or a pencil, grabs it with no weld, walks and turns while holding it, and drops it.
The plan is the thread's artifact "Website simulator plan". Another thread changes the website; this one trains.

The kept grabs (`grab_level_a` for boxes, `grab_round_level_a` for round items) have never had the website's items.
The website's items are all boxes (`src/sim/home.ts`): a 22.5 mm block of 8 g, a pen of 140 by 9.5 by 9.5 mm and 6 g,
a pencil of 120 by 8 by 8 mm and 5 g. The longest item trained was a 90 mm crayon, as a capsule.

## What changes: one task, `Scorbi-Grab-Site`

`Scorbi-Grab-Stand-Twist-Seat-Level` (the kept box grab's task) with three changes:

- **Items:** the eight boxes, and the block twice, the pen three times, the pencil three times: 16 items, 6 of them
  sticks. Every world has a box, so the solver is given one kind of shape (0064).
- **A stick lies within 20 degrees of end-on** (`STICK_YAW`), its middle where a box's would be (110 to 180 mm ahead,
  up to 40 mm to a side). The claw has no wrist; the walk that brings the robot to a pen has to line it up, as the
  website's scripted approach does today. The policy's inputs are unchanged (55): it is not told how the item is turned.
- **Stiffer item contacts** (time constant 0.01 s), which carried better in 0069 and are nearer the website's 0.006 s.

Not known before this run: whether these fingers can pinch an 8 mm stick whose middle is 4 mm over the floor. The
website's script never had to: it welds anything within 22 mm of the claw.

## Two runs, side by side

Both: 1,500 updates from `grab_level_a` at 1,500, noise 0.2, from `/workspace/Scorbi_site`.

- **A. `grab_site_a`:** seed 1.
- **B. `grab_site_b`:** seed 2. The same, so that what is kept has two seeds from the start (0073).

| Prediction | How sure |
|---|---|
| The eight boxes and the block: held standing and level for 2 s in 95% of tries or more, on both seeds. | 80% |
| The pen: held standing and level for 2 s in 50% of tries or more on at least one seed. | 50% |
| The pencil: the same in 40% or more on at least one seed. | 40% |
| The two seeds differ by less than 5 points on the boxes and by more than that on the sticks. | 60% |

**What would count as wrong, and what follows.** Sticks under 10% on both seeds: the pinch of a thin stick on the
floor is the problem, not the amount of training. Then the recorded tries say which: the fingers do not get low
enough, the stick is pushed away, or it is pinched and turns out. Boxes under 90%: the sticks cost the boxes, and the
sticks get their own network as the round items did (0065).

## Results (10 December, 11:40 UTC; both runs ended at 11:25)

Runs `2026-12-10_10-08-37_grab_site_a` and `2026-12-10_10-08-57_grab_site_b`, update 1,500, the grab's test in the
task's own world: 1,024 tries of 10 s, 64 for each of the 16 items, sight error and friction as trained. Both runs
are in Drive under `runs/grab/` (76 files, 97.7 MB each, every file verified).

| | `grab_site_a` (seed 1) | `grab_site_b` (seed 2) |
|---|---|---|
| Picked up | 99.8% | 100% |
| Held for 2 s | 99.7% | 100% |
| Held standing and level for 2 s | 98.8% | 100% |
| Pen (192 tries), held standing 2 s | 100% | 100% |
| Pencil (192 tries), held standing 2 s | 100% | 100% |
| The website's block (128 tries), held standing 2 s | 99.2% | 100% |
| The eight boxes, held standing 2 s, lowest of the eight | 96.9% (30 x 30 x 18 mm, 30 g) | 100% |
| Fell | 0.1% | 0 |
| Legs' share of steps over the rated torque | 11.2% | 8.3% |
| Claw torque while held: pen, pencil | 0.029, 0.015 N m | 0.028, 0.014 N m |

- **Predicted (80%): boxes and block at 95% or more on both seeds.** Right: 96.9% at the lowest.
- **Predicted (50%): the pen at 50% or more on one seed.** Right, and far under what happened: 100% on both.
- **Predicted (40%): the pencil at 40% or more.** Right: 100% on both.
- **Predicted (60%): the seeds differ by under 5 points on boxes and by more on sticks.** Wrong on the sticks: no difference.

So these fingers do pinch an 8 mm stick whose middle is 4 mm over the floor, in this simulator, when it lies within
20 degrees of end-on. The squeeze on a stick is a twelfth to a twentieth of the rated torque; the website thread found
that the kept round-item grab's pen and pencil slide out of so light a hold once the robot walks. Not measured here:
how far from the grip point the sticks are held, and the website's own test of these two runs (asked for).
`grab_site_a` held every item in 61 tries of 64 or more in the test that saved its states, so the carry on the
website's items (`carry_site_a`, 0075) starts from them.

## The website's own test of both runs (website thread, 10 December, about 12:00 UTC)

The site's simulator: v0.8, 2 ms steps, elliptic cone, impratio 100, no weld, no sight error, on the oak, the rug and
the threshold in turn; 32 tries a line. A carry there is the kept walk on the legs with the arm held where the grab
left it and the upper arm raised 0.4 rad, 10 s on one of 8 commands; the drop is a script that opens the claw.

| | `grab_site_a` | `grab_site_b` |
|---|---|---|
| Grab: block, pen, pencil | 31, 31, 30 of 32 | 32, 30, 30 of 32 |
| Carry (of those grabbed): block, pen, pencil | 27 of 31, 22 of 31, 15 of 30 | 27 of 32, 25 of 30, 22 of 30 |
| Drop (of those carried) | 27 of 27, 22 of 22, 15 of 15 | 27 of 27, 25 of 25, 20 of 22 |

- Both pass the site's grab line (90%) on all three items. Neither passes the carry line (90%).
- **Falls while the grab has the motors: 3 of 96 tries (a) and 3 of 96 (b), 2 to 4 s in.** My test on a flat floor had
  0.1% and none. The site's floor has a rug up to 7 mm and an 8 mm threshold; the grab was never trained on either.
- One pencil a run is missed where the site put it on the rug 170 to 300 mm away: the placement, not the network.
- Hand-over on the site: 0.128 to 0.171 m ahead, within 0.034 m sideways for a stick, up to 0.27 rad from end-on:
  inside what was trained (0.11 to 0.18 m, 0.04 m, 0.35 rad).
- The website thread would use `grab_site_b` (74 of 92 grabbed items carried, against 64).
