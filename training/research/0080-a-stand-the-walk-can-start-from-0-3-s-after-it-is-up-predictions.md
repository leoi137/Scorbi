# 0080 · A stand the walk can start from 0.3 s after it is up; predictions

10 December 2026, 16:05 UTC. Instance 64350780. GPU hours of session 2026-12-b: 6.0 of 42.

## Why

0078, last part: the website gives the legs to the walk once the robot has stood for 0.3 s, and `sit_a` is then more
than 0.1 rad from the walk's stance on some leg joint in 35 of 80 tries. The test here read the stance seconds later.

## What is new

- `check_sit.py` reads, in every stand, the leg joint furthest from the walk's stance **once the robot has stood for
  0.3 s** (15 control steps in a row), and at 0.3, 0.6, 1 and 2 s after being told. It says that joint speeds are read
  every 20 ms.
- `sit.py` keeps the step at which each robot was last told something new (`told_at`).
- Task `Scorbi-Sit-Site-Soon`: `Scorbi-Sit-Site` and `stance_soon`, 3 a second while told to stand and standing: half
  a bell 0.1 rad wide on the leg joint furthest from the stance, half a line that reaches nothing at 0.6 rad, and
  **three times as much in the first second after being told**. `Scorbi-Sit-Site-Stance` (0078) was never run.

## On the sit lane, after `sit_site_a` and its test

1. `sit_a` tested with the new reading on the elliptic cone, impratio 100, and on the pyramidal cone.
2. `sit_site_a` tested with the new reading.
3. **L. `sit_soon_a`:** `Scorbi-Sit-Site-Soon`, 1,500 updates from `getup_self_a` at 1,500, noise 0.3, seed 1; its test.
   If it does not train (it could not be tried first: the GPU's memory is full with three runs), the lane runs
   0078's `sit_stance_a` in its place.

| Prediction | How sure |
|---|---|
| `sit_a`, elliptic, once stood 0.3 s: under 80% within 0.1 rad (the website: 56%). The fault shows here when read at the right time. | 55% |
| `sit_a`, pyramidal, once stood 0.3 s: 95% or more within 0.1 rad (the website: 80 of 80). | 70% |
| `sit_site_a`, once stood 0.3 s: 90% or more within 0.1 rad. | 30% |
| `sit_soon_a`, once stood 0.3 s: 95% or more within 0.1 rad, and every sit and stand at 95% or more. | 55% |
| `sit_soon_a` on the website's test: 4 or fewer of 32 stand-ups over 0.1 rad on each sit line. | 40% |

**What would count as wrong.** `sit_a` reads 95% or more at 0.3 s on the elliptic cone here: this simulator does not
show the fault at any time, `stance_soon` has nothing to teach, and the difference is in the two simulators' servos
or contacts (2 ms against 5 ms steps did not explain it on the website). Then the next run trains with the website's
own settings read from its model file, one by one. `sit_soon_a` stands up harder to be in the stance sooner and falls
or bounces: the first-second pay is too high.
