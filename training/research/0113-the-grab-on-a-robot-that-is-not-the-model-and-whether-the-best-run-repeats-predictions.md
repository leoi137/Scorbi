# 0113 · The grab on a robot that is not the model, and whether the best run repeats; predictions

17 December 2026, 20:20 UTC. Instance 64350780. Session 2026-12-c: 10.7 of 30 GPU hours used. Written after the fifth
wave (0112) was read, and before any run or test below. Its results are in 0108.

## Why

- `grab_site_blind_reach_d` is the best end to end: after the off-model robots' approach it picks up 93% and holds
  88% to the end (the best before it: 81%). It is one run. The same step from b's lineage gave 86%, no more than its
  control (87%).
- **Every grab of this project trained on the model robot and was tested on it**, the end-to-end tests too: there
  the off-model robots lend their stops, and the model robot grabs. The walk has a tolerance test (0107); the grab
  has none.

## What is new

`real.py`, `Scorbi-Grab-Site-Blind-Reach-Real`: `-Blind-Reach` with the walk's ranges on the robot: body 50 g lighter
to 350 g heavier, servo gain 0.6 to 1.25, damping 0.75 to 1.6, torque limit 0.6 to 1.2, gyro and tilt off for the try,
joint readings a step late in half the tries. Not in it: a delay between policy and servos (the grab's action term has
none), foot grip, zero offsets, and anything about the claw's own fingers.

Two tests in that world: the **tolerance reach test** (`check_grab.py`, place off by up to 50 / 40 / 20 mm), and
**end to end with both halves off-model** (the off-model robots' stops, an off-model robot grabbing; not the same
robot in both halves: each half draws its own).

## Runs

4,096 robots, 1,000 updates, the parent's own action noise.

| Run | Task | From | Seed |
|---|---|---|---|
| `grab_site_blind_reach_real_d` | `-Blind-Reach-Real` | `grab_site_blind_reach_d` at 1,000 | 1 |
| `grab_site_blind_reach_d2` | `-Blind-Reach` | `grab_site_blind_reach_d` at 1,000: the control | 1 |
| `grab_site_blind_reach_e` | `-Blind-Reach` | `grab_site_blind_wide_d` at 1,000: `reach_d`'s step again | 2 |
| `grab_site_blind_reach_real_a` | `-Blind-Reach-Real` | `grab_site_blind_reach_a` at 1,000 | 1 |

Tests of each: blind at 30 and 80 mm, the reach test, the tolerance reach test, and end to end three ways (model
approach; off-model approach; off-model approach and an off-model robot grabbing). The two new tests are also run on
`reach_d`, `reach_a` and `wide_b2` as they are.

## Predictions

| Prediction | How sure |
|---|---|
| `reach_d` picks up under 85% in the tolerance reach test (94% on the model robot). | 60% |
| `reach_d`, end to end with both halves off-model: under 80% (93% with the model robot grabbing). | 55% |
| `reach_real_d` picks up 5 points more than `reach_d` in the tolerance reach test. | 55% |
| `reach_real_d` picks up within 3 points of `reach_d` in the reach test on the model robot. | 55% |
| `reach_real_d`, end to end with both halves off-model: 85% or more. | 40% |
| `reach_e`, end to end after the off-model approach (the model robot grabbing): 88% or more. | 50% |
| `reach_d2`, the same test: within 4 points of `reach_d` (93%). | 55% |
| `reach_d2` drops in 10% of tries or more at 30 mm. | 30% |

**What would count as wrong.** If `reach_d` loses nothing in the tolerance test, the grab is as tolerant as the walk
was and the ranges do not reach it. If `reach_e` is near 82% (the control of the fifth wave), `reach_d` was a lucky
run and what is kept is an 82 to 87% grab.
