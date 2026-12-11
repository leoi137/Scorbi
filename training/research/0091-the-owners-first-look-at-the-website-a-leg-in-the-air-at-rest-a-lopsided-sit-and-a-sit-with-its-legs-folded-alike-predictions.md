# 0091 · The owner's first look at the website: a leg in the air at rest, a lopsided sit; and a sit with its legs folded alike; predictions

11 December 2026, 06:50 UTC. Instance 64350780. GPU hours of session 2026-12-b: 20.8 of 42.

## What the owner saw (website live since 05:35 UTC; three screenshots, 06:36 UTC)

1. With no key pressed the robot stands with one leg in the air.
2. Sat, it does not sit "normally": one leg points up, no two legs are folded alike.
3. Minor: the walk looks fine and not fluid.

## 1. The leg in the air is the walk's own, and it was in my test files since 7 December

`rough_keep_plain_a` at 4,000, its own `eval/4000_flat` (32 tries a command, the last 10 s of 20):

| Command | Each foot on the floor, share of the time (fl, fr, rl, rr) | All four down |
|---|---|---|
| Stand | 1.00, 1.00, 1.00, **0.00** | 0% |
| Forward 0.18 m/s | 0.50, 0.72, 0.85, 0.40 | 8% |
| Forward 0.7 mph | 0.45, 0.51, 0.47, 0.52 | 2% |
| Turn left | 0.49, 0.64, 0.66, 0.45 | 7% |
| Sideways left | 0.48, 0.76, 0.68, 0.40 | 1% |

- **In 32 of 32 tries it stands on three feet, the rear right off the floor all the time**, in one pose (leg joints
  -0.01 1.39 2.70 / 0.10 0.94 2.71 / -0.34 0.62 2.71 / 0.25 1.32 2.50, no spread over seeds). The stance is
  0 0.71 2.38 on every leg.
- Why: the walk is paid for the speed it is told, and charged for torque, action rate and a fall. Nothing is paid for
  feet on the floor or for a pose at rest. Three feet hold a 1.25 kg body as cheaply as four. The test called it a
  pass (stood 20 s, did not drift) and its `fidget_at_rest` and foot readings were recorded and never made a line.
  **A test that passes a three-legged stand is the miss here; the reading existed.**
- 3. goes with it: at a slow walk the four feet do not share the work (0.40 to 0.85); at 0.7 mph they do (0.45 to
  0.52). The slow gait limps. The style terms of November (0009 to 0015: paired steps, fidget, drag, bounce) were
  tried on v0.5 and lost on the website's score, which did not look at any of this.

Two ways to four feet at rest, not started here:
- **The website's:** with no command for a moment, give the legs to the sit network's "stand" (`sit_a` ends within
  0.1 rad of the stance on every leg joint, which is four feet down), and back to the walk at a key. No training. To
  be measured by the website before anything ships: the hand-over from a walk stopped at any point of its step.
- **The walk's:** more updates from 4,000 with a reward at a zero command for the stance and four feet down, and for
  feet that share a slow walk. It mends 3 as well, changes the network every carry has frozen inside it, and needs
  the website's full test again. Next on the GPU when a lane is free, with its own note.

## 2. The sit is lopsided because nothing was asked of the legs

`Scorbi-Sit` pays, told to sit: upright 2, low 3, motors at rest 3. `sit_a` sat (mean of 1,024): fl 0.68 1.64 2.70,
fr 1.05 1.62 2.26, rl -1.05 -0.11 2.70, rr -1.05 1.62 1.31. `sit_b` found another such pose (0088), which I wrote down
as "a different pose" and did not look at. Both pass every line of the test; the test has no line for what a sit
looks like.

**What "normally" is taken to mean:** the website's scripted sit, the one the owner made: body straight down onto
its belly, each foot 45 mm further out, all legs alike. With the body at 37 mm that is hip turn 0, hip lift 1.21,
knee 2.13 on every leg (`sit_pose.py`, forward kinematics of `scorpion.xml`; straight down without stepping out is
7 to 13 mm short at the knee's and hip's limits).

## What is new

- `sat_tidy`: told to sit, 3 a second with every leg joint at that pose, less in a straight line with the mean
  distance, 0 at 1 rad. (In the stance it already pays 0.75; the last quarter is only to be had sat.)
- Task `Scorbi-Sit-Tidy`. Nothing else differs from `Scorbi-Sit`. 5 updates trained (`sat_tidy` read 0.17).

## Runs, seed 1, tested as `sit_b` was (both cones)

- **T1. `sit_tidy_a`**: 0076's recipe, from `getup_self_a` at 1,500, 1,500 updates.
- **T2. `sit_tidy_from_a`**: from `sit_a` at 1,500, 1,000 updates (starts when the lane of FB is free).

Read from the recordings while sat: each leg joint's mean, and the furthest any is from the pose.

| Prediction | How sure |
|---|---|
| T1 sits with every leg joint's mean within 0.2 rad of the pose. | 60% |
| T1 holds every sit and stand at 95% or more and 95% or more of stand-ups are within 0.1 rad of the stance at 0.3 s. | 65% |
| T2 does both of these too. | 40% |
| T1 stands up no faster at its fastest joint than `sit_a` (9.4 rad/s). | 60% |

**What would count as wrong.** A tidy pose and a worse stand-up: the legs spread out have further to come back, and
the pose is to be moved toward the stance. A pose still lopsided: the straight line pulls too weakly against
"motors at rest" (a foot pressed on the floor costs torque), and the pose's height is to be fitted to where the belly
rests.

## Added 11 December, 07:00 UTC: the website measured the stand at rest (its working copy, not committed, not live)

Once the walk's command has been still for 0.3 s, `sit_a` told to stand takes the legs; the next move key gives them
back. All 12 walk keys, 16 tries each, held 1 to 3 s, on oak, rug and threshold, read 3 s after the release:

| | Today | With the stand |
|---|---|---|
| Four feet down at 3 s | 5 of 192 | 170 of 192 |
| Three / two feet down | 135 / 51 | 19 / 2 |
| Leg joint furthest from the stance | 0.67 rad | 0.06 rad |
| Body height at rest | 62 mm | 73 mm |
| Falls | 0 | 0 |

- By floor, with the stand: oak 72 of 72, rug 55 of 60, threshold 43 of 60. All four down a median 0.84 s after the
  release, worst 1.08 s.
- The 22 without: 15 on the 8 mm threshold, where the stand holds its flat-ground pose and one foot hovers 0.2 to
  5.9 mm; 7 end in the walk's three-legged stand (in 2 the stand never took over, in 5 the walk had the legs again
  by 3 s; not traced).
- A key pressed again 0.1 to 2.5 s after: no falls; 190 of 192 reach half the asked speed (today 192). One D pressed
  just as the stand took over turned at 0.27 rad/s for 2 s.
- The website's full test passes with it; sit-then-W 31 of 32 (one try on the threshold sat to 53 mm).
- What shows: the body rises 11 mm when it comes to rest and drops again when it walks off.

So the website's way mends the leg in the air on a flat floor without training. It does not mend the walk: today
two feet are up in a quarter of stops, and the walk's own stand is 11 mm lower than the stance. Put to the owner.

## Results of T1 and T2, 11 December 07:45 UTC

Both passed every line the sit's test has, on both cones. Read while sat (mean of 1,024; hip turn, hip lift, knee):

| | fl | fr | rl | rr | Furthest joint from the pose | Body |
|---|---|---|---|---|---|---|
| The pose | 0 1.21 2.13 | | | | | 37 mm |
| `sit_a` | 0.68 1.64 2.70 | 1.05 1.62 2.26 | -1.05 -0.11 2.70 | -1.05 1.62 1.31 | 1.32 rad | 38.9 mm |
| T1 `sit_tidy_a` | 0.02 1.05 2.15 | 0.28 1.50 1.97 | -0.15 0.67 2.70 | -0.04 1.21 2.04 | 0.57 rad | 42.3 mm |
| T2 `sit_tidy_from_a` | 0.01 1.29 2.71 | 1.05 1.55 2.10 | -1.05 0.34 2.71 | -1.05 1.42 1.31 | 1.05 rad | 42.8 mm |

| Prediction | How sure | Result |
|---|---|---|
| T1 sits with every leg joint's mean within 0.2 rad of the pose. | 60% | **Wrong.** Seven of twelve are; the rear left leg is 0.54 and 0.57 off, the front right 0.28 and 0.29. No robot of 1,024 has every joint within 0.3. |
| T1 holds every sit and stand at 95% or more, and 95% of stand-ups are within 0.1 rad at 0.3 s. | 65% | **Right.** 99.7 to 100%; 99.1% and 100% (elliptic 98.0% and 100%). |
| T2 does both. | 40% | **Wrong** on the pose (three hips still turned to their limit), right on the test. |
| T1 stands up no faster than `sit_a` (9.4 rad/s). | 60% | **Right.** 7.0 rad/s; it sits down at 8.5. T2 stands up at 10.0. |

- **T1 is half a tidy sit**: no hip is turned out any more and no leg is in the air, but the four legs are folded to
  four depths. `sat_tidy` read 1.18 of 1.5 at the end of training: on average 0.19 rad from the pose, and it stayed
  there. The second "wrong": the straight line pays too little for the last tenths of a radian.
- **The pose was fitted to the wrong height.** Both rest with the body at 42 to 43 mm, not 37.
- **T2, from `sit_a`, kept `sit_a`'s sit.** A sit that is already learned is not unlearned by this reward in 1,000
  updates; T1's start from the get-up was the better one.
- The website's stand at rest went live at 07:38 UTC (its commit 15405f9). Its 7 stops on three feet were all within
  0.17 m of a wall or furniture, where the bumper's push keeps the command just over "still"; a walk that rests on
  four feet (0092) would cover those.

Next: 0093.
