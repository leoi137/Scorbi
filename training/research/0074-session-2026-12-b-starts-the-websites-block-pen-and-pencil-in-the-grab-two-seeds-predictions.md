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
