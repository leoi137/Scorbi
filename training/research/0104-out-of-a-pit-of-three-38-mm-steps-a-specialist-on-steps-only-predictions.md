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
