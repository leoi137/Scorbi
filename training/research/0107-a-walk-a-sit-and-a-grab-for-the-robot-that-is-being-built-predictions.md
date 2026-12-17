# 0107 · A walk, a sit and a grab for the robot that is being built; predictions

17 December 2026, 07:40 UTC. Instance 64350780 (RTX 5060 Ti, 16 GB). Session 2026-12-c: 0 of 30 GPU hours used.

## Why

The owner's goal is the real robot, about two weeks out. The website's networks were trained for the website: the
model's own mass and servos, and an item whose place is known on every step. Three things are known to be untrue of
the robot that is being built, and each has a kept network that depends on it:

1. **The walk.** Walk C (`flat_rest2_site_crawl2_calm_exact_b` at 1,000) trained with production.py's eight
   disturbance groups: foot grip 0.5 to 1.3, body mass -50 to +150 g, servo gain and damping 0.75 to 1.25, torque
   limit 0.8 to 1.2, 0 to 2 control steps of delay, 0.02 rad of zero offset, shoves, hand-offs. Read against the
   build, three things are outside them: a hobby servo under load is weaker and slower than that; the build is
   heavier than the model; and every reading of every test is right and on time, but for noise that averages out.
2. **The sit.** It reads the claw's angle and was trained with the claw shut; holding the website's block
   (claw at -0.05 rad) it folds the legs when told to stand (0102).
3. **The grab.** It is told where the item is on every step, 10 mm wrong. The detector's results (0106) say it cannot
   be: the lens is 105 mm over the floor and level and sees no floor nearer than 230 mm, and the claw takes an item
   70 to 220 mm ahead of the body's origin. **The whole grab happens under the camera's view.** The robot has one
   sighting from before, carried over the last steps of the walk without odometry.

## What is new in the code (`session-2026-12-c`)

- `scorbi_lab/real.py`: walk C's task with one change each, and all three: `-Motors` (gain 0.6 to 1.25, damping 0.75
  to 1.6, torque limit 0.6 to 1.2), `-Heavy` (-50 to +350 g: 1.20 to 1.60 kg), `-Sensing` (for a whole try the gyro
  off by up to 0.1 rad/s an axis and the tilt by up to 0.03, and in half the tries the joint readings one control step
  old), `-Real`. MuJoCo has no speed limit on an actuator; in this model the damping is what limits a servo's speed
  (the full 1.18 N·m is eaten at 6.9 rad/s), so "slower" is more damping: 4.3 rad/s at 1.6.
- `evaluate.py --as_trained`: the test's robots are the task's randomised ones, with its delay, zero offsets and
  noise. Shoves, hand-offs and arm moves stay off, so a cell is still one command. Run in `-Real`, this is the
  **tolerance test**. Every walk test before this one is of the nominal robot.
- `sit.py`, `Scorbi-Sit-Tidy-Close-Held`: the live sit's task with the claw stopped at an angle between shut and
  0.15 rad in 7 tries of 10, up to 50 g more on the finger, and the stand's stance counted on the legs and the arm
  only. An item is not simulated: the squeeze's torque is left out.
- `grab.py`, `Scorbi-Grab-Site-Blind`: the policy's three numbers for the item are where it was seen when the try
  began, frozen in the body's frame, off by up to 30 mm ahead, 15 mm to the side, 10 mm up; the grip point once the
  claw is around it, as before. Same 55 inputs, so the kept grab carries over.

Why 30 and 15 mm: a distance read from the foot of a box in the picture is off by 6% for one degree of tilt at
0.3 m (18 mm), and the blind steps after it add their own; the direction is good to a fraction of a degree. This is
an estimate. The approach itself (walk C steered by a simulated detector to a stop over the item) is not simulated
yet; it would replace the estimate with a measured spread, and is the next step if the hours allow.

## Runs

All 4,096 robots but the sit (2,048, as its parent). One seed each: a difference between two of them under a few
points is not a finding.

| Run | Task | From | Updates |
|---|---|---|---|
| `walk_motors_a` | `-Calm-Exact-Motors` | walk C at 1,000 | 1,000 |
| `walk_heavy_a` | `-Calm-Exact-Heavy` | walk C at 1,000 | 1,000 |
| `walk_sensing_a` | `-Calm-Exact-Sensing` | walk C at 1,000 | 1,000 |
| `walk_real_a` | `-Calm-Exact-Real` | walk C at 1,000 | 1,000 |
| `sit_close_held_a` | `Scorbi-Sit-Tidy-Close-Held` | `sit_tidy_a2` at 1,000, noise 0.3 | 1,000 |
| `grab_site_blind_a` | `Scorbi-Grab-Site-Blind` | `grab_site_b` at 1,500, noise 0.2 | 1,500 |

Tests, the same for the kept network and the new one:

- walk: the tolerance test (all the flat test's commands, 32 robots each, in `-Real`, `--as_trained`); the website's
  two tests of the nominal robot (`site_stop`, `site_crawl2`); the house ground and the flat floor of `run_rough.sh`.
- sit: `check_sit.py` with nothing in the claw, and with the claw stopped at -0.05 rad (the block) and at 0.10 rad.
- grab: `check_grab.py` in `-Blind` with the remembered place right (0/0/0), and off by 10/10/10, 20/15/10, 30/15/10
  and 40/15/10 mm; and in `Scorbi-Grab-Site`, where the item is seen on every step.

About 8 GPU hours with the tests. The other 22 are for what these results ask for: more updates of the walk that
does best, a second seed of anything that is to be kept, and the simulated approach.

## Predictions

| Prediction | How sure |
|---|---|
| Walk C falls in 3% or more of the tolerance test's tries. | 60% |
| `walk_real_a` falls in half as many of them as walk C, or fewer (if walk C falls at all). | 65% |
| `walk_real_a` passes as many tries of `site_stop` and `site_crawl2` as walk C, to within 2 each. | 50% |
| Of the three single changes, `-Motors` takes the most falls off the tolerance test. | 50% |
| The kept sit, claw stopped at -0.05 rad: standing 2 s after told in under half of the robots. | 80% |
| `sit_close_held_a`, the same test: 95% or more. | 70% |
| `sit_close_held_a` with nothing in the claw: within 2 points of the kept sit in every phase. | 70% |
| The kept grab, blind with the place right: still holds to the end in 95% or more. | 60% |
| The kept grab, blind at 30/15/10 mm: picks up under 60%. | 65% |
| `grab_site_blind_a`, blind at 30/15/10 mm: picks up 70% or more. | 70% |
| `grab_site_blind_a`, blind at 30/15/10 mm: picks up 85% or more. | 45% |

**What would count as wrong.** If walk C does not fall in the tolerance test, the ranges are still inside what it
learned and the walk needs a bench-measured servo, not wider guesses. If the blind grab stays under 70% at 30 mm
after training, a remembered place is not enough and the camera has to see the grab: tilted down, or a second
sensor at the claw. That is a decision about the build, and the owner needs it before the head is printed.

## Added 17 December 10:20 UTC, after the first six runs were read (results in 0108), before any of these

The six runs and their tests were done by 09:56 UTC: 2.2 GPU hours, not 8. What they ask for:

- **A control for the walk.** `walk_motors_a` passes 703 of 736 in the tolerance test (walk C 669) and all of the
  nominal flat test, but 468 of 512 slow commands (walk C 493). `walk_heavy_a` lost 18 slow commands with nothing
  gained. No run trained walk C on for 1,000 updates in its own task, so what 1,000 more updates cost by themselves is
  not known. `walk_c_on_a`: walk C's task unchanged, from walk C at 1,000, 1,000 updates, seed 1.
- **A second seed** of the two that would be kept: `walk_motors_b` (seed 2), `grab_site_blind_b` (seed 2),
  `sit_close_held_b` (seed 2).
- **How wrong the remembered place may be.** `grab_site_blind_a` picks up 92% at 30/15/10 mm and 87% at 40/15/10.
  Tested on at 50/25/10, 60/30/10 and 80/40/10 mm. New task `Scorbi-Grab-Site-Blind-Wide` (50/25/10 mm in
  training); `grab_site_blind_wide_a`: from `grab_site_blind_a` at 1,500, 1,000 updates, seed 1.

| Prediction | How sure |
|---|---|
| `walk_c_on_a` passes 483 or more of the 512 slow commands (within 10 of walk C). | 60% |
| `walk_c_on_a` passes 659 to 679 of the tolerance test (within 10 of walk C). | 70% |
| `walk_motors_b` passes 695 or more of the tolerance test. | 65% |
| `walk_motors_b` passes under 485 slow commands. | 55% |
| `grab_site_blind_b` picks up 88% or more at 30/15/10 mm. | 65% |
| `grab_site_blind_a` at 60/30/10 mm picks up 70% or more. | 50% |
| `grab_site_blind_a` at 80/40/10 mm picks up under 60%. | 65% |
| `grab_site_blind_wide_a` at 60/30/10 mm picks up 5 points more than `grab_site_blind_a` does there. | 55% |
| `grab_site_blind_wide_a` at 30/15/10 mm is within 3 points of `grab_site_blind_a`. | 60% |
| `sit_close_held_b`, claw stopped at -0.05 rad: standing 2 s after told in 99% or more, every phase. | 80% |
