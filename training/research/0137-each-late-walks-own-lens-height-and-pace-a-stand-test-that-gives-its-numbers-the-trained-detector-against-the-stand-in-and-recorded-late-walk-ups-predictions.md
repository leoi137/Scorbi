# 0137 · Each late walk's own lens height and pace, a stand test that gives its numbers, the trained detector against the stand-in, and recorded late walk-ups; predictions

19 December 2026, 08:36 UTC (committed then; the tests started 08:37 UTC). Instance 64350780, after session 2026-12-d (0136). Tests and renders only: no training.
Written before any test below. Everything here is simulation of a robot that has not been built.

## Why

Four things were left open in `SESSION-2026-12-d.md` that need nothing from the owner:

1. Every walk-up of session d took walk C's lens height and pace (93.5 mm, 1.23; 0110) for every walk. `a2` and `f`
   were never measured.
2. The stand test reports pass or fail. Its failures were once read as creeping when they were a millimetre of
   body height (0130).
3. Every walk-up used a simulated detector (`check_approach.py`). The trained one, `det_b` (0106), has never been
   shown a walk-up.
4. There are no recorded poses of a late walk-up, so there is no clip of one.

## Done before this note, and not a prediction

`0110`'s method was rebuilt as a script (training orb backup, `pace.py`) and run on session c's recorded walk-ups
(`dev/c3`, 32 robots each) to check it reproduces 0110 before using it on other walks:

| Recording | Body height walking | Lens, true height walking | Walked / asked in the blind end |
|---|---|---|---|
| walk C, model robot, model's numbers (`approach_nominal`, 0110's source) | 61.6 mm | 91.8 mm | 1.230 (159 mm for 129) |
| walk C, model robot, fitted numbers (`approach_fitted`) | 61.7 | 91.8 | 1.270 |
| walk C, off-model robots, on time (`approach_fitted_real`) | 61.6 | 91.2 | 1.029 (robots' 10th to 90th: 0.81 to 1.18) |

0110 says 61.7 mm and 162 mm for 132 asked (1.227), and took the lens as body + 31.5 mm, rounded to 93.5. The
script reproduces it. Two things it shows that 0110 does not: the lens's true height is 1.7 mm under 93.5 because
the body walks a little nose down, and **the off-model robots walk about 1.0 for each metre asked, not 1.23.**
The blind end is the steps after the last frame that changed the robot's belief, up to its stop.

## The tests

Code: branch `session-2026-12-d` with this note, in a new folder `/workspace/Scorbi_e1` on the GPU. One change from
`4eb4c1e`: `evaluate.py` adds to each stand cell which line each try crossed (fell, height, tilt, distance) and each
try's lowest and mean body height and the distance it ended from its start. Pass and fail are unchanged.

| Job | Test | Robots | Control |
|---|---|---|---|
| Recordings | Walk-ups of walk C and `a2` at five steps late, walk C's numbers, 32 tries recorded | 1,024 off-model | The same tests unrecorded: walk C 48.4% reach (0124), `a2` 98.9% (0126) |
| Own numbers, measure | Walk-ups of `a2` (1,000) and `f` (2,000) on the model robot with the model's numbers, recorded, as 0110 measured walk C | 1,024 model | walk C's `approach_nominal` |
| Own numbers, use | Walk-ups of `a2` and `f` on time and five steps late with their own two numbers, then the kept late grab (`grab_site_blind_reach_late_d`) from each stop | 1,024 off-model | The same with walk C's numbers (0126, 0128, 0130) |
| Stand | `stand` and `stand_shoved`, walk C, `a2`, `f`, on time and five steps late | 96 off-model a cell | Five steps late is 0130's test again |
| Detector | Session c's recorded walk-ups (`approach_fitted`, model robot; `approach_fitted_real`, off-model; 32 tries each) replayed in MuJoCo with a room and a floor `det_b` never trained on, the lens's picture drawn every 0.1 s, `det_b` run on it | 64 recorded walk-ups | The stand-in's reading of the same frames |

A walk's own numbers are 0110's: lens = body height while walking + 31.5 mm, pace = walked over asked in the blind
end, both on the model robot. The detector test reads `det_b`'s box the way the walk-up reads the stand-in's: the
direction from the box's middle, the distance from where its bottom edge meets the floor with the lens taken as level
at 93.5 mm. It also reads it with the lens's true pose (an upper bound), and counts frames where the item is in view
and `det_b` has no box on it at confidence 0.3, and boxes that are not on the item.

## Predictions

| # | Prediction | How sure | Wrong if |
|---|---|---|---|
| 1 | The recorded walk-ups give the unrecorded tests' numbers: walk C at five steps late 48.4% reach, `a2` 98.9%. | 85% | Either differs by more than 1 point |
| 2 | `a2` and `f` carry the body 0 to 1.5 mm lower than walk C on the model robot, so their lens by 0110's rule is 92.0 to 93.5 mm. | 70% | Either is outside 92.0 to 93.5 |
| 3 | Their pace in the blind end is 1.05 to 1.35. | 60% | Either is outside |
| 4 | With their own numbers the four walk-ups (`a2`, `f`; on time, five steps late) reach the item within 3 points of the same walk-up with walk C's. | 60% | Any differs by more than 3 points |
| 5 | `f` on time still reaches under 88% with its own numbers: its miss is to the side (38 mm, 0130) and neither number is about the side. | 80% | 88% or more |
| 6 | The new stand report gives 0130's counts again at five steps late (stands 78, 67, 35; shoved 72, 63, 34, within 2 each) and every failed stand that did not fall failed on the height line alone; none on distance. | 85% | A count off by more than 2, or any failure on distance |
| 7 | On time the order is the same (walk C stands most, `f` least), every failure is again on height, and each walk's median lowest height is within 1 mm of its height at five steps late. | 60% | Any of the three is not so |
| 8 | `det_b` has a box on the item in 80% or more of the frames where the item is in view between 0.23 and 0.5 m from the lens, and in 60 to 90% between 0.5 and 1.3 m. The stand-in loses 2 frames in 10 at every range. | 55% | Either band is outside |
| 9 | Direction from `det_b`'s box is within 1 degree of the truth in 90% of its found frames. The stand-in's is within 0.5. | 65% | Under 90% |
| 10 | Distance from `det_b`'s box with the walk-up's rule reads short of the stand-in's noise-free reading by 0 to 25 mm at the median (the box's bottom edge is the item's near side, 0106). | 55% | The median is outside 0 to 25 mm short |
| 11 | `det_b` puts fewer than 0.5 boxes a frame on things that are not the item. | 60% | 0.5 or more |

## What I will conclude

- **Own numbers.** A walk's own two numbers are worth using if its walk-up reaches 2 points more or better with them
  at both latenesses and the grab after it picks up no less (more than 1 point). Otherwise walk C's numbers serve it
  and the table for the build stands as it is. Either way, the numbers to measure on the built robot are the same
  two, and the off-model pace above says one robot's pace may not be another's.
- **Stand.** A failure counts as creeping only if it failed on the distance line. A walk whose stands fail on height
  alone stands; how low it stands is the number to give.
- **Detector.** The stand-in is fair to the walk-up if `det_b` finds the item in 70% or more of frames from 0.3 to
  1.2 m and its direction and distance errors fall inside the stand-in's (direction 0.5 degree, distance from a 1
  degree tilt and 0.5 degree jitter) in 80% or more of found frames. Otherwise the session's walk-up numbers overrate
  the camera, and the proposal is to replay the walk-up with `det_b`'s errors in place of the stand-in's (a test,
  not training). This is one rendered room per walk-up with one 25 mm block, not a real camera or a real floor.
- **Recordings.** If prediction 1 is wrong, the recorded tries are not the tests in the table, and the clips say so.

Nothing here trains, and nothing here is a product claim.
