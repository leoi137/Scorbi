# 0076 · Sit and stand up as one network: the kept get-up, told which to do; one run; predictions

10 December 2026, 11:40 UTC. Instance 64350780. GPU hours of session 2026-12-b: 1.6 of 42. The two carry runs of
0075 are at update 150 of 1,500.

## Why

On the website, sit and stand up have to be a network (the owner, 9 December); bow, wave and dance stay scripted.
Standing up from any pose is what the kept get-up already does (`getup_self_a`: 99.8% from its back, the website's
test 11 of 11). Sitting down is new.

## What is new: `scorbi_lab/sit.py`, task `Scorbi-Sit`

The get-up's task (`Scorbi-GetUp-Lie-Rated-Self`) with one more input, `posture` (0 stand, 1 sit), the last of 52.
It starts as the kept get-up (SCORBI_START_APPEND=1: a zero weight for the new input), noise 0.3.

- Told to stand: the get-up's rewards (2 upright, 3 at the standing height, 3 in the stance, a second).
- Told to sit: 2 upright, 3 for the body down at the belly's height (origin at 45 mm), 3 for being at rest there
  (the torques' squares summed, 37% at 0.2 N^2 m^2). No pose of the legs is asked for.
- What it is told flips every 2.5 to 5 s; a try is 10 s. Six tries of 10 start standing; the others are let go
  turned any way, as the get-up's.

## One run, after `carry_site_a` and its test

- **E. `sit_a`:** `Scorbi-Sit`, 1,500 updates from `getup_self_a` at 1,500, seed 1.

The test (told to sit: sitting within 2 s; told to stand: standing within 2 s; let go on its back: standing) is
written while it trains.

| Prediction | How sure |
|---|---|
| Told to sit from standing, it is sitting (origin under 53 mm, upright) 2 s later in 90% of tries or more. | 60% |
| Told to stand from sitting, it is standing 2 s later in 90% or more. | 70% |
| Let go on its back and told to stand, it stands in 95% or more, as the kept get-up. | 60% |
| Sitting, the torques' squares summed are under a quarter of standing's. | 50% |

**What would count as wrong.** It never sits (it stands whatever it is told): the zero weight on the new input gives
no gradient to start from at this noise, and the sit gets tries that start sitting. It sits by falling over: the
reward for upright is too small beside the one for being low.
