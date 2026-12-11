# 0093 · The tidy sit, fitted to where the belly rests and paid for being close; predictions

11 December 2026, 07:45 UTC. Instance 64350780. GPU hours of session 2026-12-b: 21.7 of 42.

## Why

0091: `sit_tidy_a` passes the sit's test and is half tidy: 0.19 rad from the pose on average, one leg 0.57 off, and
the pose was fitted to a body at 37 mm where the belly rests at 42.

## What is new

- The pose for a body at 42 mm: hip turn 0, hip lift 1.12, knee 2.10 (`sit_pose.py`, between its rows for 39 and
  45 mm). The feet just touch the floor, 45 mm further out than in the stance.
- `sat_close`: told to sit, 3 a second times exp(-(mean square distance from the pose) / 0.05 rad^2): 0.24 where
  `sit_tidy_a` is, 0.82 at 0.1 rad, 0.95 at 0.05.
- Task `Scorbi-Sit-Tidy-Close`: Sit-Tidy with that pose in `sat_tidy` too, and `sat_close`. 5 updates trained
  (`sat_close` read 0.05).

## Run

**T3. `sit_tidy_a2`**: from `sit_tidy_a` at 1,500, 1,000 updates, seed 1, **2,048 robots, not 4,096**: the two walks
of 0092 take 11.4 of the GPU's 16 GB and a third run of 4,096 does not fit. Tested as T1.

| Prediction | How sure |
|---|---|
| T3 sits with every leg joint's mean within 0.2 rad of the fitted pose. | 55% |
| Eight robots of ten or more have every leg joint within 0.2 rad of it. | 40% |
| T3 holds every sit and stand at 95% or more, and 95% of stand-ups are within 0.1 rad at 0.3 s. | 70% |

**What would count as wrong.** Still four depths: then the legs cannot be moved once the belly is down (the feet
drag, or it costs more at rest than it pays), and the pose is to be reached on the way down, by a reward that pays
during the descent, or by training from the get-up again with both terms from the first update.
