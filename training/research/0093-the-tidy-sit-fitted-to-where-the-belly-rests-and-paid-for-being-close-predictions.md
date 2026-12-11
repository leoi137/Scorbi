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

## Result, 11 December 08:40 UTC

T3 `sit_tidy_a2` (1,000 updates, 2,048 robots). Read while sat, mean of 1,024 (hip turn, hip lift, knee):

| | fl | fr | rl | rr | Furthest joint from the pose | Robots with every joint within 0.2 rad | Body |
|---|---|---|---|---|---|---|---|
| The fitted pose | 0 1.12 2.10 | | | | | | 42 mm |
| T1 `sit_tidy_a` | 0.02 1.05 2.15 | 0.28 1.50 1.97 | -0.15 0.67 2.70 | -0.04 1.21 2.04 | 0.58 rad | 0% | 42.3 mm |
| T3 `sit_tidy_a2` | 0.04 1.21 2.04 | 0.02 1.30 1.99 | -0.05 1.22 2.06 | 0.03 1.30 1.99 | 0.18 rad | 100% | 27.6 mm |

| | `sit_a` (on the website) | T3 | T3, elliptic cone |
|---|---|---|---|
| Each sit and stand held at 2 s | 99.9 to 100% | 99.9 to 100% | 99.9 to 100% |
| First stand within 0.1 rad of the stance at 0.3 s | 99.6% | 95.3% | 92.7% |
| Later stand-ups within 0.1 rad | 100% | 100% | 100% |
| Stand-up: fastest joint | 9.4 rad/s | 5.5 rad/s | 6.0 rad/s |
| Sit-down: fastest joint | 8.4 rad/s | 5.8 rad/s | 6.0 rad/s |
| Stood from its back or side at 2 s | 99.6% | 100% | 100% |

| Prediction | How sure | Result |
|---|---|---|
| Every leg joint's mean within 0.2 rad of the fitted pose. | 55% | **Right.** The furthest is 0.18. |
| Eight robots of ten have every leg joint within 0.2 rad. | 40% | **Right.** All 1,024; none within 0.1. |
| Holds at 95% or more, 95% of stand-ups within 0.1 rad at 0.3 s. | 70% | **Right**, but for the first stand on the elliptic cone, 92.7%. |

- **A tidy sit**: the four legs are folded alike, the left pair and the right pair each to within 0.01 rad, the two
  sides 0.09 apart. It is not at the pose: each hip is lifted 0.1 to 0.2 rad further, and the body rests at 28 mm,
  not 42. With every foot lifted clear the belly sits lower than it did propped on T1's low rear leg; the pose was
  fitted to T1's height and T3 found the floor under it. It is the scripted sit's look all the same.
- **It also moves more gently**: 5.5 and 5.8 rad/s at its fastest joint against `sit_a`'s 9.4 and 8.4, well under the
  servo's 9.6. Not asked for; the legs have less far to go.
- The first stand, from where a robot is let go, is 4 points worse than `sit_a`'s. The website uses the stand at
  rest since 07:38 UTC, so its stop test is the line that matters there.

To the website for its full test and its stop test. One seed, two steps (T1 then T3).

## One more run: the recipe in one step, another seed

**T4. `sit_tidy_b`**: `Scorbi-Sit-Tidy-Close` from `getup_self_a` at 1,500, 1,500 updates, seed 2, 2,048 robots.

| Prediction | How sure |
|---|---|
| T4 sits with every leg joint's mean within 0.2 rad of the fitted pose, and passes the test as T3 does. | 50% |

Wrong would say that T3 needed T1's rough sit first, and the recipe is two steps.
