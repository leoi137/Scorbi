# 0115 · Joint readings up to 0.1 s late: the kept walk, sit and grab tested, and a grab trained for it; predictions

18 December 2026, 11:05 UTC. Instance 64350780. Session 2026-12-d begins with this note: the owner builds the robot
(v0.92, on the bench supply) from 19 December and asked that the idle GPU be used for everything that needs nothing
from him. Written before any run or test below. Results go in a results note of their own.

## Why

- 0114, scored in 0108: an off-model robot drops the item in 53% of the tries whose joint readings are one control
  step (0.02 s) late and in 5% of those on time. Nothing else measured went with the drops.
- How late the built robot reads is not known. The owner's bring-up logs (`hardware/servo-bringup/logs` of
  Autonomous-Robotics, 16 December) show a loop that reads one servo's 15 feedback bytes and sleeps 10 ms going round
  in 16.6 ms: about 7 ms a read over a Mac's USB adapter. Fifteen servos asked one at a time would be about 0.1 s,
  five control steps. Asked all at once (the bus's sync read, if the HLS firmware has it) they would answer within
  one step. **The 0.1 s is my inference from one log on another computer, not a measurement of the robot.**
- Every -Real task and test so far has readings 0 or 1 step late. Nothing has met 2 or more.

## What is new in the code

- `real.py`: `reset_sensing(late_steps=(lo, hi))` and a kept history of 8 steps, in place of one step. `(1, 1)`, the
  default, draws the same random numbers as before: the first test below checks that an old result comes out again.
- Tasks `Scorbi-Grab-Site-Blind-Reach-Late`, `Scorbi-Sit-Tidy-Close-Held-Late`, `...-Calm-Exact-Late`: the -Real
  tasks with every try 0 to 5 steps late, drawn evenly.
- `--late SHARE/STEPS` for `check_grab.py`, `check_sit.py` and `evaluate.py --as_trained`: `1.0/5` has every robot
  five steps late.

Only the joint angles and speeds are late. The gyro and the tilt are read as before (the IMU is on its own bus), and
nothing is added between the policy and the servos: the walk has its 0 to 2 steps there, the grab and the sit none.

## Tests (no training)

On off-model robots (the -Real tasks), every robot late by the same number of steps: 0, 1, 2, 3, 5.

| Network | Test |
|---|---|
| `grab_site_blind_reach_real_d` (kept) | the tolerance reach test as in 0113 (half the robots one step late): must give 0113's 93 / 89 / 16 / 4 again |
| the same | the tolerance reach test at each lateness |
| `grab_site_blind_reach_real_e` | the same at 0, 2, 5 |
| `sit_close_held_a` (kept) | the sit's tolerance test, claw free, at each lateness |
| `sit_close_held_real_a` | the same at 2, 5 |
| walk C (kept) | the walk's tolerance test, 736 tries, at each lateness |

## Runs

| Run | Task | From | Robots, updates, seed |
|---|---|---|---|
| `grab_site_blind_reach_late_d` | `-Blind-Reach-Late` | `grab_site_blind_reach_real_d` at 1,000 | 4,096, 1,000, seed 1 |
| `grab_site_blind_reach_real_d3` | `-Blind-Reach-Real` | the same: the control | 4,096, 1,000, seed 1 |

Both are tested at 0, 2 and 5 steps late, in the tolerance reach test as it was, and end to end with both halves
off-model. The run is started before the tests are read, because the GPU is otherwise idle; if the kept grab turns
out not to need it, that is a result too.

## Predictions

"Held" is held to the end in the tolerance reach test, every robot late by the number given.

| Prediction | How sure |
|---|---|
| The reproduction gives 93 / 89 / 16 / 4 to within one point each. | 85% |
| `reach_real_d` holds 92% or more with every robot on time (0113's mixture: 89%). | 60% |
| `reach_real_d` holds under 80% with every robot one step late. | 60% |
| `reach_real_d` holds under 50% at three steps late. | 60% |
| `reach_real_d` holds under 30% at five steps late. | 65% |
| The kept sit stands 2 s after told in 95% or more of first stands at two steps late. | 55% |
| The kept sit: under 90% at five steps late. | 55% |
| Walk C falls in none of 736 tries at two steps late. | 60% |
| Walk C falls in 20 or more of 736 tries at five steps late. | 60% |
| Walk C passes under 400 of 736 at five steps late (0108: 669 with half the robots one step late). | 55% |
| `reach_late_d` holds 75% or more at five steps late. | 45% |
| `reach_late_d` holds within 4 points of its control with every robot on time. | 50% |
| The control (`reach_real_d3`) holds within 5 points of `reach_real_d` at five steps late: training on alone does not teach it. | 70% |

**What would count as wrong.** If the kept grab holds 80% or more at five steps late, the drops of 0114 did not come
from lateness as such but from something that goes with one step of it in these robots (the speed readings being a
step old while the gyro is not, say), and the bus's read time matters less than I told the owner. If `reach_late_d`
is no better than its control at five steps late, a network without memory cannot be trained out of it this way, and
the answer is in the robot's software: read all servos at once, or predict the joints forward by the commands sent.

## Not in this note

The soft TPU claw the owner sent a description of on 18 December (longer fingers, opens to 91 mm, 0.294 N m effort
limit, range -21 to +53 degrees): no model of it exists here, its meshes were not sent, and the owner is still
deciding. Every grab of the project is for v0.8's claw. v0.91 and v0.92 are in Autonomous-Robotics under `hardware/`;
neither has a simulator model. v0.91's legs and arm are v0.9's files; its central mass estimate is 1,433 to 1,468 g,
and without the 125 g pack about 1,300 to 1,340 g, both inside the 1.20 to 1.60 kg the -Real tasks draw from.
