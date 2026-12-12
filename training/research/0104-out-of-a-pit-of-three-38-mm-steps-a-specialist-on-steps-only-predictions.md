# 0104 · Out of a pit of three 38 mm steps: a specialist on steps only; predictions

11 December 2026, 23:56 UTC. Instance 64350780. GPU hours of session 2026-12-b: 37.9 of 42.

## Why

Request 21 of the video orbs (priority 1; the Account 1 orb reports the owner's "just go for it"): a run that
climbs out of the pit of episode 196 of the house test (`steps_inv`, level 9: three steps of 38 mm, the robot starts
at the bottom), with a stage where it is still stuck and the stage where it first gets out (`moved_m` of 1.0 m or
more), recorded on the same tiles. Its count over all 40 runs in `runs/walk`: levels 7 to 9 are left 0 times in 59
walks each; the tallest step climbed is level 6 (26 mm), in 2 of 59 walks, by `rough_keep_under1_a2` at 2,000.

No walk was ever trained for it: on the house ground one tile in twenty is a pit, and a robot reaches its upper
levels only by doing the eleven other pieces too.

## Runs

New tasks `Scorbi-Velocity-Rough-Pit` and `-Pit-Under2`: the Under1 (or Under2) task on `terrain.pit_terrain` (steps
only: four columns in five pits, one in five pyramids, the same ten levels), robots started as high as level 6,
commands mostly forward (-0.05 to 0.25 m/s, 0.05 sideways, floor 0.045 m/s: the sampler refuses a range that does not
reach below zero, which the first 5-update trial found), little turn, no spinning, standing 2%. Both from
`rough_keep_under1_a2` at 2,000.

- **P1. `rough_pit_a`**: -Rough-Pit, 4,500 updates, seed 1. Starts now in W23's lane: **W23 (0103) is stopped at
  about update 400 and not read**; W22b, W23b and W24 are not run. House test at 0, 500, 1,000, ... 4,000 and last.
- **P2. `rough_pit_under2_a`**: -Rough-Pit-Under2, 3,000 updates, seed 1. Starts when W22's lane and the carry's are
  both done (two rough runs fill the GPU). House test at 0, 500, ... 2,500 and last.

Both are specialists: they are not asked to walk backward, fast sideways or to spin, so the flat test will fail and
that is not a finding. Whether a climb is within the motors' rating is read from the recording: joint speeds
against the servo's 9.6 rad/s (the simulator already holds the torque to the model's 1.18 N·m).

| Prediction | How sure |
|---|---|
| P1 gets out of the pit of episode 196 (level 9, `moved_m` 1.0 m or more) at one stage or more. | 25% |
| P1 gets out of a pit of level 7 or higher in one recorded walk or more. | 50% |
| P1 at its last stage gets out of every recorded level-6 pit. | 55% |
| P2 gets out of a pit one level higher than P1's highest, or more. | 30% |

**What would count as wrong.** Stuck at level 6 or 7 after 4,500 updates on nothing but steps: then it is not
practice that is missing. The policy does not see the step (only the critic has the ground scan), and a blind
foot has to find 38 mm by hitting it; the next thing to try is a policy that is given the scan, or a taller
default stance, and that is a new session.

## Added 12 December 00:05 UTC, before any result: one run, tested stage by stage, stopped by the clock

- **P2 is not run.** A house test takes 7.4 GB and a pit run 5.7 of the GPU's 16.3: two pit runs leave no room to
  record either.
- **P1 will not reach 4,500 updates.** Beside the carry and W22 it trains at 4.1 s an update; the session ends at
  04:05 UTC. Its training is stopped at 03:00 UTC wherever it is, so the last recordings and the copy to Drive fit.
- **The stages are recorded while it trains** (`pit_watch.sh`, the same house test as `run_rough.sh`, one at a time):
  updates 0, 500, 1,000 and so on as each checkpoint appears, from when the carry and W22 are done (about
  01:10 UTC). `run_rough.sh` was taken off the run, so there is no flat test and no `eval_done.json`; the flat test
  of a walk that is only told to go forward says nothing.
- The first 5-update trial failed on the command ranges (the sampler refuses a range that does not reach below
  zero); fixed before P1 started at 23:58 UTC.

## Read at 01:40 UTC, the run at update 2,058 of 4,500 (1.5 s an update since the carry ended)

The pit of episode 196 (`steps_inv`, level 9), and every pit the house test records (one walk a level), `moved_m`
of 1.0 m or more:

| Stage | Episode 196 `moved_m` | fell | Pits left, by level | Forward speed in the pits of levels 7, 8, 9 (all robots, told 0.18 m/s) |
|---|---|---|---|---|
| 0 (the parent) | 0.155 | no | 0 to 4 and 6 | 0.036, 0.019, 0.026 |
| 500 | 0.137 | no | 0 to 6 | 0.043, 0.034, 0.026 |
| 1,000 | 0.299 | yes | 0 to 7 | 0.113, 0.061, 0.055 |
| 1,500 | 0.308 | no | 0 to 7 | 0.130, 0.058, 0.039 |

Level 7 (three steps of about 30 mm) is left from update 1,000 on, which no recording of the 40 runs before did.
Levels 8 and 9 are not. Falls on the whole house ground: 1,698, 1,268, 1,157, 1,167 (the parent's own task: 846 at
its 2,000; this test starts every robot on a tile, the specialist no longer walks the other pieces as well).

## Results, 12 December 03:45 UTC

P1 `rough_pit_a` (run folder `2026-12-11_23-58-38_rough_pit_a`) reached its 4,500 updates at about 02:40 UTC, before
the clock stopped it; all ten stages were recorded. W22's house test, run again alone: 782 falls (C: 715).

The pit of episode 196 (`steps_inv`, level 9, three steps of 37.5 mm; the robot starts at the bottom, told 0.18 m/s):

| Stage | `moved_m` | fell | Pits left (recorded walk of each level) | Forward speed in all pits of levels 7, 8, 9 | House falls |
|---|---|---|---|---|---|
| 0 (the parent) | 0.155 | no | 0 to 4, 6 | 0.036, 0.019, 0.026 | 1,698 |
| 500 | 0.137 | no | 0 to 6 | 0.043, 0.034, 0.026 | 1,268 |
| 1,000 | 0.299 | yes | 0 to 7 | 0.113, 0.061, 0.055 | 1,157 |
| 1,500 | 0.308 | no | 0 to 7 | 0.130, 0.058, 0.039 | 1,167 |
| 2,000 | 0.527 | yes | 0 to 7 | 0.131, 0.082, 0.064 | 1,054 |
| 2,500 | 0.592 | no | 0 to 7 | 0.096, 0.060, 0.072 | 1,106 |
| 3,000 | 0.507 | yes, at 6.3 s | 0 to 7 | 0.133, 0.125, 0.081 | 1,170 |
| **3,500** | **1.556** | yes, at 15.8 s | **0 to 9** | 0.131, 0.112, 0.091 | 1,043 |
| 4,000 | 0.718 | yes, at 11.0 s | 0 to 8 | 0.138, 0.132, 0.112 | 967 |
| **4,500** | **2.511** | **no** | **0 to 9** | 0.139, 0.133, 0.094 | 957 |

- **At 4,500 it climbs out and walks on.** Read from the recording (`poses.npz` over `ground.npz`): the ground under
  the body rises 37, 75 and 113 mm by 6, 8 and 10 s, the body is 1.0 m from its start at 10.3 s, and it walks the
  rim to 2.51 m by 20 s without a fall. No jump in the path: the largest move in one 0.02 s step is 7.6 mm.
- **At 3,500 it first gets out**, by the same three steps and at the same 10.3 s, then walks onto the next tile's
  step (ground at 149 mm) and falls there at 15.8 s, 1.56 m from the start.
- **At 4,000 it is back in the pit**: two steps up (body 94 mm higher at most), a fall at 11.0 s, 0.72 m.
- **Within the motors' rating, as far as the recording says.** Leg joint speeds from the recorded poses (50 a second,
  so the mean over each 0.02 s, not a peak inside it): at 4,500 the fastest is 9.1 rad/s, under the servo's 9.6;
  at 3,500 the fastest is 10.4 rad/s, with 2 joint-steps in 10,000 over 9.6. The torque is held to the model's
  1.18 N·m by the simulator.
- It is one recorded robot in one pit. Over all robots in level-9 pits the speed is 0.094 m/s of the 0.18 told at
  4,500: most get out or part of the way, not all.

| Prediction | How sure | Held? |
|---|---|---|
| P1 gets out of the pit of episode 196 at one stage or more. | 25% | **Yes**: at 3,500 and at 4,500. |
| P1 gets out of a pit of level 7 or higher in one recorded walk or more. | 50% | **Yes**, from 1,000 on. |
| P1 at its last stage gets out of every recorded level-6 pit. | 55% | **Yes.** |
| P2 gets out of a pit one level higher than P1's highest. | 30% | **Not run.** |

**Read.** What was missing was practice: a walk whose training ground is one tile in twenty a pit never learns the
top levels, and the same walk given nothing but steps leaves a 30 mm pit after 1,000 updates and a 38 mm pit after
3,500. I gave it one chance in four. It does it blind (the policy has no ground scan). It is a specialist: it was
not asked to walk backward, sideways or to spin and has no flat test; it is footage and a starting point, not a
walk for the remote control. Whether the house walk can be given the pits without losing the rest is not known.
