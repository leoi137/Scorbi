# 0114 · The off-model grab twice more, which robots drop, and the sit on a robot that is not the model; predictions

17 December 2026, 22:50 UTC. Instance 64350780, on for 15.1 of the session's 30 hours. Written after the sixth wave
(0113) was read, and before any run or test below. Its results are in 0108.

## Why

- **Off-model robots pick the item up and then drop it.** In the grab's tolerance test `grab_site_blind_reach_d`
  picks up 91% (the model robot: 94%) and holds 73% to the end (89%); it drops in 28% of tries (5%). 1,000 updates on
  such robots (`grab_site_blind_reach_real_d`) bring it to 93% and 89%, and end to end with both halves off-model to
  89% and 86%. That is one run.
- Which robots drop is not known: the weak claw, the weak legs, the heavy body or the late readings.
- **The kept sit (`sit_close_held_a`) has only ever met the model robot**, as the grab had.

## What is new

- `Scorbi-Sit-Tidy-Close-Held-Real` (`real.py`): the sit's task with the same ranges on the robot as the grab's and
  the walk's. `check_sit.py` in it is the sit's tolerance test.
- `check_grab.py --by_robot`: each robot's servo gains, torque limits and body mass beside how its try went.

## Runs

| Run | Task | From | Robots, updates, seed |
|---|---|---|---|
| `grab_site_blind_reach_real_d_b` | `-Blind-Reach-Real` | `grab_site_blind_reach_d` at 1,000 | 4,096, 1,000, seed 2 |
| `grab_site_blind_reach_real_e` | `-Blind-Reach-Real` | `grab_site_blind_reach_e` at 1,000 | 4,096, 1,000, seed 1 |
| `sit_close_held_real_a` | `Scorbi-Sit-Tidy-Close-Held-Real` | `sit_close_held_a` at 1,000, noise 0.3 | 2,048, 1,000, seed 1 |

Tests: the grabs as in 0113. The sit's tolerance test with the claw free and stopped at -0.05 rad, for the kept sit
and the new one; the new one also on the model robot. `--by_robot` on the tolerance reach test of `reach_d` and of
`reach_real_d`, 2,048 robots each.

## Predictions

| Prediction | How sure |
|---|---|
| `reach_real_d_b` holds 85% or more to the end in the tolerance reach test (`reach_real_d`: 89%; `reach_d`: 73%). | 60% |
| `reach_real_d_b`, end to end with both halves off-model: picks up 85% or more. | 55% |
| `reach_real_e`, end to end with both halves off-model: picks up 85% or more (`reach_e`: 83%). | 50% |
| `reach_real_e` falls in under 8% of those tries (`reach_e`: 14%). | 50% |
| The kept sit in its tolerance test, claw free: standing 2 s after told in 95% or more, every stand. | 55% |
| The same with the claw stopped at -0.05 rad: 95% or more. | 50% |
| `sit_close_held_real_a` in the tolerance test: 98% or more, both claws, every stand. | 55% |
| Of `reach_d`'s off-model robots, the third with the weakest claw drops twice as often as the third with the strongest, or more. | 60% |

**What would count as wrong.** If the two new grabs hold under 80% to the end in the tolerance test,
`reach_real_d` was a lucky run. If the drops do not go with the claw's strength, the cause is in the body (a lean
the legs cannot hold, readings a step late), and a stronger claw servo on the build would not help.
