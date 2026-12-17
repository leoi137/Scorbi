# 0111 · The blind grab with the error the approach leaves, and the walk and the grab end to end; predictions

17 December 2026, 15:30 UTC. Instance 64350780. Session 2026-12-c: 6.6 of 30 GPU hours used. Written after the third
wave (0109) and the approach's three runs (0110) were read, and before any run or test below. Their results are in
0108 and 0110.

## Why

- The best blind grab so far is `grab_site_blind_wide_b` (b at 1,500, then 1,000 updates with the place up to 50 / 25 mm
  off): 91% at 30 mm, 86% at 60, 80% at 80, drops 6 to 7%, knocks away 1 to 2%. It is one run. The same second step
  from a gave 90% at 30 mm and drops of 11 to 12%; in one step from the kept grab it gave 80%.
- The approach (0110) leaves robots that are not the model off by up to 39 mm ahead and 35 mm to the side in 95% of
  tries (most: 56 and 71), and 13 to 19 mm in height. No grab has trained with 40 mm to the side.
- No test has handed the walk's stop to the grab. Walk C rests with the body at 62.8 mm and its own leg pose; every
  grab starts in the model's stance at 73.5 mm.

## Runs

New task `Scorbi-Grab-Site-Blind-Approach`: Grab-Site-Blind with the place off by up to 50 mm ahead, 40 to the side,
20 up. 4,096 robots, 1,000 updates each, the parent's own action noise.

| Run | Task | From |
|---|---|---|
| `grab_site_blind_wide_d` | `-Blind-Wide` | `grab_site_blind_c` at 1,500 |
| `grab_site_blind_wide_b2` | `-Blind-Wide` | `grab_site_blind_wide_b` at 1,000: the control |
| `grab_site_blind_approach_a` | `-Blind-Approach` | `grab_site_blind_wide_b` at 1,000 |
| `grab_site_blind_approach_b` | `-Blind-Approach` | `grab_site_blind_wide_a` at 1,000 |

Tests: both ladders, sight on every step, and a new one at 50 / 40 / 20 mm ("approach").

**End to end**, a new test (`check_approach.py --save_state`, `check_grab.py --from_approach`): each of 1,024 robots
starts the grab where an approach left it: the item (one of the sixteen) where the point truly was, the remembered
place what the robot believed, the body at the height and the legs in the pose walk C stopped in. Run for the model
robot's approach (`fitted`) and the off-model robots' (`fitted_real`), and for both with the grab's own start pose in
place of the walk's. The grab's robot is the model in all four: the off-model robots lend their stop places only.

## Predictions

| Prediction | How sure |
|---|---|
| `grab_site_blind_wide_d` picks up 88% or more at 30 / 15 / 10 mm. | 60% |
| `grab_site_blind_wide_d` picks up 80% or more at 60 / 30 / 10 mm. | 55% |
| `grab_site_blind_wide_d` drops under 9% at 30 / 15 / 10 mm. | 55% |
| `grab_site_blind_wide_b2` picks up within 3 points of `wide_b` (91%) at 30 / 15 / 10 mm. | 60% |
| `grab_site_blind_wide_b2` drops 10% or more at 30 / 15 / 10 mm (as a's control did). | 40% |
| `grab_site_blind_wide_b` picks up 80% or more in the approach test (50 / 40 / 20 mm). | 50% |
| `grab_site_blind_approach_a` picks up 4 points more than `wide_b` in the approach test. | 50% |
| `grab_site_blind_approach_a` picks up within 3 points of `wide_b` at 30 / 15 / 10 mm. | 60% |
| `grab_site_blind_approach_b` picks up within 5 points of `approach_a` in the approach test. | 50% |
| End to end, `wide_b` after the model robot's approach, the walk's pose: picks up 80% or more. | 40% |
| The same with the grab's own start pose: picks up 88% or more. | 60% |
| End to end, `wide_b` after the off-model robots' approach, the walk's pose: 8 points fewer than after the model robot's, or fewer still. | 55% |

**What would count as wrong.** If the grab does well from its own start pose and badly from the walk's, the hand-off
is the fault, and the grab has to train from states the walk stops in (as the carry trained from the grab's:
`SCORBI_BANK`). If `wide_d` is as poor as `wide_c`, `wide_b` was a lucky run and the keeper is whichever of the two
second-step runs repeats.
