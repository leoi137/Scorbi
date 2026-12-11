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

## Added 11 December, 09:10 UTC: the website's tests of T3 (not shipped; the website still runs `sit_a`)

- **Swapped in alone it fails the website's get-up from the side**: right 26 of 32, left 30 of 32 (`sit_a` 32 of 32;
  the bar is 95%). Not the sit and not the get-up network: a robot let fall has no key pressed, so the stand at rest
  (0091) takes the legs 15 control steps in, while it still falls, and the get-up only starts at step 25. In those
  10 steps T3's stand rolls the robot toward its back, and the get-up then stays stuck about 120 degrees from upright
  with the legs folded for the whole 10 s. `sit_a` gets the same 10 steps and its legs happen to do no harm.
- **With the stand at rest allowed only within 15 degrees of upright** (the website's own line for "standing";
  uncommitted there, the owner is asked), T3 passes every line and is a little better than `sit_a` as live: sit
  32 of 32 at 29 mm and 7.7 rad/s (38 mm, 10.1 rad/s); sit then W 32 of 32 (31); stops on four feet 178 of 192 (175);
  a key pressed again reaches half the asked speed in 570 of 576 (566); no falls. Four feet are down a median 0.90 s
  after the release (0.84 s).
- **For training:** in 8 tries of 8 the kept get-up (`getup_self_a`) could not stand from that half-rolled pose. It
  was trained from robots let go in any orientation with the legs where they fell, not from a pose a network had
  folded the legs into. A get-up trained from such poses would be sturdier. Not started.
- My tests could not have seen this: they test the sit alone, and the fault is in two networks handing the legs over
  during a fall, which only the website's test has.

## T4's result, 11 December 09:40 UTC

`2026-12-11_08-38-33_sit_tidy_b`, 1,500 updates in one step, seed 2. Sat (mean of 1,024): fl -0.03 1.14 2.18,
fr -0.01 1.15 2.13, rl 0.00 1.12 2.17, rr 0.02 1.16 2.16; the furthest joint 0.08 rad from the pose, every robot
within 0.2. Holds 99.8 to 100%; first stand within 0.1 rad 97.7% (elliptic 95.6%), later 100%; fastest joint
4.9 rad/s standing up, 6.2 sitting down.

| Prediction | How sure | Result |
|---|---|---|
| T4 sits within 0.2 rad of the fitted pose and passes as T3 does. | 50% | **Right**, and nearer the pose than T3. |

- The recipe works in one step and with another seed.
- **But the pose is 14 mm too high, and T4 shows it by reaching it**: T4 rests level with the body at 42 mm, T3
  level at 28 mm (both within 1 degree of level; `sit_a` sat tilted 9 degrees at 39 mm). 28 mm is the belly on the
  floor. At 42 mm T4 holds itself on its four feet: a crouch, not a sit. T1 was propped at 42 mm by one low leg, and
  I fitted the pose to that. For a robot that should rest its motors when sat, T3 is the sit; it is the one the
  website tested. A one-step recipe for T3's sit would use the pose for a body at 28 mm (hip lift about 1.3, knee
  about 2.1); not run.
