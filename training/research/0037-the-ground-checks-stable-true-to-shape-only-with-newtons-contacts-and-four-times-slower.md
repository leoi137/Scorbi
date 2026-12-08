# 0037 · The ground checks: stable, true to shape only with Newton's contacts, and four times slower

6 December 2026, 11:15 UTC. Instance 64350780. Code: branch `v0.8`. Results of 0036; the numbers are in
`/workspace/checks/` on the instance (`summary.txt`, one JSON per job, `house/`).

## The ground's true shape (`--kind pit`, 256 robots, zero actions, 6 s)

A robot holding its stance on the floor of a 20 mm pit. Mean base height over the pit's floor:

| Ground in the simulator | Collision detection | Base height | |
|---|---|---|---|
| plane (every earlier run) | MuJoCo-Warp's | 71.68 mm | the reference |
| triangle mesh | MuJoCo-Warp's | 91.68 mm | 20 mm high: the mesh is collided as its convex hull |
| height field | MuJoCo-Warp's | 60.78 mm | 10.9 mm low. Not explained |
| height field | Newton's | 72.27 mm | pass |
| triangle mesh | Newton's | 72.08 mm | pass |
| plane | Newton's | 72.07 mm | 0.4 mm over the reference |

So ground that is not a plane needs `use_mujoco_contacts=False`: Newton's collision pipeline, with the contact
stiffness of Isaac Lab's rough-ground preset (`ke` 160,000, `kd` 1,100). That is a change against all 33
earlier runs. What it does to a walk on a plane, with nothing else changed, on 4,096 robots told 0.18 m/s:
`remote_a` (iteration 5,800) walks 0.1725 m/s for 0.1668 and stands 65.4 mm high for 64.5; no falls either way.
On the usual evaluation, all 23 commands by 32 seeds on a plane with Newton's contacts (`evaluate.py --task
Scorbi-Velocity-Flat-Remote-NewtonContacts --batch newton_flat`), it passes 736 of 736 with no fall, as it does
with MuJoCo-Warp's. The motor marks of the two were not compared.

## The pass lines of 0036

Mixed ground (random heights to 20 mm, blocks to 30 mm, slopes to 20°, waves), Newton's contacts, 20 s, 4,096
robots unless said. Robot-steps per second; falls per robot-minute.

| Ground | Driver | Steps/s | Not a number | Overflow lines | Falls |
|---|---|---|---|---|---|
| plane, MuJoCo-Warp's contacts | `remote_a` | 359,704 | 0 | 0 | 0 |
| plane, Newton's contacts | `remote_a` | 341,448 | 0 | 0 | 0 |
| plane, Newton's contacts, 2 solver steps | `remote_a` | 207,263 | 0 | 0 | 0 |
| height field, 25 mm cells | `remote_a` | 117,535 | 0 | 0 | 0.35 |
| height field, 15 mm cells | zero | 106,693 | 0 | 0 | 0 |
| height field, 15 mm cells | random | 97,474 | 0 | 0 | 0.03 |
| height field, 15 mm cells | `remote_a` | 73,412 | 0 | 0 | 0.62 |
| height field, 15 mm cells, 2 solver steps | `remote_a` | 62,910 | 0 | 0 | 0.60 |
| triangle mesh, 15 mm cells | `remote_a` | 63,167 | 0 | 0 | 0.24 |
| height field, 10 mm cells | `remote_a` | 57,018 * | 0 | 0 | 0.25 |
| height field, 15 mm cells, 3 m tiles | `remote_a` | 82,427 * | 0 | 0 | 0.35 |
| height field, 15 mm cells, 1,024 robots | `remote_a` | 58,535 * | 0 | 0 | 0.65 |
| height field, 15 mm cells, 256 robots | `remote_a` | 33,425 * | 0 | 0 | 0.59 |

\* Another job of mine was on the GPU at the same time from 10:45 UTC: these speeds are low by an unknown amount.

1. **No crash, no state that is not a number: holds** on every job that ran, zero, random and `remote_a`.
2. **No base 0.25 m above its tile's origin: holds.** The highest was 241 mm, a robot that had walked up a
   neighbouring tile. Over the ground straight under it the highest base on the house ground was 111 mm.
3. **No overflow line: holds.** No log has the word. I also looked for "exceed", "increase", "capacity" and
   "truncat" and found none. I do not know that Newton's pipeline prints anything when it runs out of room for
   contacts, so this line is weaker than it reads.
4. **Half the plane's speed: fails at every cell size.** 25 mm cells run at a third of the plane's speed, 15 mm
   at a fifth. From 256, 1,024 and 4,096 robots on the house ground the cost is about 5 ms a control step plus
   9 µs per robot, for 3 µs per robot on a plane, so more robots would not help.

Line 4 was a line about hours, not about whether the physics can be trusted. The decision: train on the 15 mm
height field with one solver step and report what it costs. Two solver steps changed neither the falls nor the
speed of `remote_a` (0.60 for 0.62; 0.0678 m/s for 0.0684) and cost 14%.

## What was wrong with the checks themselves

- **A 2.0 m tile is not a whole number of 15 mm cells.** Each tile's mesh was 1.995 m wide, leaving 5 mm slots
  between tiles. The training ground uses 2.1 m tiles (140 cells), and `house_terrain` refuses a tile that does
  not fit.
- **A 1 m border.** A robot walks 3.6 m in 20 s. On ground with nothing on it (`--kind plain`) `remote_a` "fell"
  0.37 times per robot-minute: all of them robots walking off the edge of the world. So the falls in the table
  above are not falls on the ground, and I cannot say how many are. The checks now have a 4 m border; on it the
  flat tiles of the house ground give 0.00 falls in 170 robot-minutes.
- **The queue script.** Its `job` function overwrote the loop's robot count, so random actions on 1,024 and 256
  robots did not run on the mixed ground (exit 2, an argument error). They ran on the house ground instead, below.
- **The curled rug corner** rose up to 40 mm above its rug, 65 mm above the floor. The catalog's 10 to 40 mm is
  above the floor. Fixed before any training; the baseline below is from before the fix and is run again.

## The training ground, and `remote_a` on it before any training

`terrain.house_terrain`: 15 mm cells, 2.1 m tiles, 10 levels by 20 columns, all height fields. Thresholds,
bars and door tracks (ridges, 5 to 25 mm), rugs and mats (5 to 25 mm, half with a curled corner), small things
on the floor (blocks, 8 to 40 mm), grout and vent slots (grooves, 2 to 10 mm), random rough ground (3 to 20 mm),
waves, ramps to 25° both ways, steps of 5 to 40 mm both ways, and flat tiles. Left out because a height field
cannot make them: a ceiling, a rug that slides, toys that roll, soft ground. They need their own check.

Stability on it, alone on the GPU, 20 s:

| Robots | Driver | Steps/s | Not a number | Overflow lines | Falls | Highest base over the ground | Fastest upward |
|---|---|---|---|---|---|---|---|
| 256 | zero | 34,287 | 0 | 0 | 0 | 89 mm | 0.08 m/s |
| 256 | random | 34,347 | 0 | 0 | 0 | 95 mm | 0.42 m/s |
| 1,024 | zero | 77,064 | 0 | 0 | 0 | 90 mm | 0.11 m/s |
| 1,024 | random | 72,720 | 0 | 0 | 0 | 100 mm | 0.42 m/s |
| 4,096 | random | 98,100 | 0 | 0 | 0 | 108 mm | 0.50 m/s |
| 4,096 | `remote_a` | 84,556 | 0 | 0 | 0.20 per robot-minute | 106 mm | |

The do-nothing robot never falls and never moves: every fall and every metre below is the walk's own.

`remote_a`, told 0.18 m/s forward, the nominal robot, by piece (falls per robot-minute; forward speed on the
easiest level, the middle one and the hardest):

| Piece | Falls | Speed, level 0 | Level 5 | Level 9 |
|---|---|---|---|---|
| flat | 0.00 | 0.17 | 0.17 | 0.17 |
| grooves | 0.10 | 0.17 | 0.15 | 0.12 |
| waves | 0.09 | 0.17 | 0.13 | 0.09 |
| ramps down from the start | 0.00 | 0.17 | 0.09 | 0.07 |
| ramps up from the start | 0.00 | 0.17 | 0.08 | 0.02 |
| rough | 0.25 | 0.17 | 0.10 | 0.06 |
| ridges | 0.04 | 0.16 | 0.04 | 0.03 |
| rugs | 0.08 | 0.17 | 0.08 | 0.02 |
| small things | 1.01 | 0.16 | 0.12 | 0.09 |
| steps down from the start | 0.12 | 0.17 | 0.07 | 0.05 |
| steps up from the start | 0.00 | 0.16 | 0.02 | 0.02 |

All levels together it walks 0.110 m/s, 61% of what it is told; a quarter of the robots average under
0.058 m/s. It rarely falls. It stops: at ridges from about 15 mm, at steps up from about 10 mm, on the steeper
ramps. Its falls are among the small things from level 7 (blocks of about 30 mm and over; 4.1 per robot-minute
on the hardest level).

This repo's own copy of the ground (`ground.py`, rays cast down on the generated mesh) against the simulator's
ground: under zero actions the underside of every pressing foot is between 1.2 mm under the copy and 0.1 mm
over it (median 0.4 mm under). So the copy is where the simulator's ground is, to about a millimetre. Under a
walk 0.1% of pressing feet read 33 mm or more under it. I take these for feet against the side of a block, where
the copy smears a wall over one cell; I have not checked that. 2,863 of 6.4 million rays missed the mesh and
read zero.

The robot collides with 19 shapes (5 boxes, 10 capsules, 4 balls). Its 44 drawn meshes do not collide.

## The predictions of 0036

| Prediction | How sure | Result |
|---|---|---|
| The height field with MuJoCo-Warp's contacts runs at all. | 60% | It runs, and puts the robot 10.9 mm too low. Held as written; useless in practice. |
| Lines 1 to 3 hold at 15 mm cells on 4,096 robots with zero actions and `remote_a`. | 75% | Not tested as written (MuJoCo-Warp's contacts). With Newton's contacts they hold. |
| Random actions overflow `njmax` 800 somewhere on the rough ground. | 60% | Wrong. No overflow line on any job. |
| Line 4 holds at 25 mm cells and fails at 10 mm. | 50% | Wrong. It fails at 25 mm too. |
| The mesh with MuJoCo-Warp's contacts fails the pit check. | 65% | Held: 20 mm high. |
| `remote_a` falls more than 5 times per robot-minute on the mixed ground. | 70% | Wrong: 0.62 at most, and part of that was the edge of the world. It stops instead of falling. |
| `remote_a` averages under half of 0.18 m/s on the mixed ground. | 55% | Held on the mixed ground (0.068 m/s). On the house ground it is 0.110 m/s, over half. |

## The task, and the two runs that start now

`Scorbi-Velocity-Rough` (`rough.py`) is `Scorbi-Velocity-Flat-Remote` with: the house ground; a level rule
(up when a robot covers 70% of what its commands ask without falling, down on a fall or under 40%); Newton's
contacts; each foot's grip 0.1 to 1.3 for 0.5 to 1.3; a critic that also sees the ground around the body
(13 by 11 points every 30 mm), each foot's force and grip; and a reset, counted as time up, for a robot that
walks off the terrain. Commands, rewards, the eight disturbance groups and the policy's 51 inputs are unchanged.
That is six changes at once against the flat task. They are what "on terrain" means here; the probes after
these two change one thing each against this task.

- `rough_start_a`: from `remote_a` at 5,800 updates (policy as saved; the critic's 151 new inputs start with
  zero weights, so it starts as the saved critic). Seed 1, 1,500 updates.
- `rough_scratch_a`: from nothing. Seed 1, 1,500 updates.

Each is then tested on the house ground at 0, 500, 1,000 and 1,500 updates (the table above, same tiles, same
commands) and on the flat floor of the earlier runs with every command of the usual evaluation.

| Prediction for 1,500 updates | How sure |
|---|---|
| `rough_start_a` walks faster than `remote_a`'s 0.110 m/s over all levels of the house ground. | 80% |
| `rough_start_a` is ahead of `rough_scratch_a` on the house ground, in speed over all levels. | 85% |
| `rough_scratch_a` passes fewer than 600 of the flat floor's 736 tests; `rough_start_a` passes 700 or more. | 65% |
| `rough_start_a` still stops at steps up of 25 mm and over (under 0.05 m/s on levels 6 to 9 of that piece). | 60% |
| A 1,500-update run takes over 35 minutes of training (the flat runs took 18). | 75% |

What would count as wrong about starting from `remote_a`: a first hundred updates in which its reward falls and
does not come back, which would mean the widened critic or the new contacts broke the saved walk.
