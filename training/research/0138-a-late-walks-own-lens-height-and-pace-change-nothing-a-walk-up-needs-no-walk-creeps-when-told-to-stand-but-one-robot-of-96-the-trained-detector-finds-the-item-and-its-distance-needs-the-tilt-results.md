# 0138 · A late walk's own lens height and pace change nothing a walk-up needs; no walk creeps when told to stand but one robot of 96; the trained detector finds the item and its distance needs the tilt; results

19 December 2026, 09:03 UTC. Instance 64350780, after session 2026-12-d. Predictions: 0137 (committed 08:36 UTC). Code
`f931b1c` and `1094e65` in `/workspace/Scorbi_e1`, `521c1cd` for the detector. The tests ran from 08:37 to 09:00 UTC.
Tests and renders only: nothing was trained. Everything is simulation of a robot that has not been built.

**One fix after 0137 was committed:** the first stand tests (08:37 to 08:40 UTC) stopped with an error: a name the new
report used was already the shove's in the same function. Renamed in `1094e65`, which changes no number, and all six
stand tests ran again from 08:40 UTC. No result was read before the fix.

## Score

| # | Prediction | Result | |
|---|---|---|---|
| 1 | The recorded walk-ups give the unrecorded tests' numbers (48.4%, 98.9%), within 1 point | walk C 49.1%, `a2` 99.0% | **Right** |
| 2 | `a2` and `f` carry the body 0 to 1.5 mm under walk C; lens 92.0 to 93.5 mm | 2.3 and 2.4 mm under; lens 90.8 and 90.7 mm | **Wrong** |
| 3 | Their pace in the blind end is 1.05 to 1.35 | 1.11 and 1.14 | **Right** |
| 4 | With own numbers each walk-up is within 3 points of the same with walk C's | -0.9, -0.2, -1.7, -0.1 | **Right** |
| 5 | `f` on time stays under 88% with its own numbers | 79.8% | **Right** |
| 6 | Stand at five steps late gives 0130's counts within 2, every failure on height alone, none on distance | 78/72, 67/63, 35/34, exactly 0130's; every one of 227 failures on height alone | **Right** |
| 7 | On time: same order, every failure on height, medians within 1 mm of five steps late | Order and medians hold; one `f` try failed on distance too | **Wrong**, by one try of 576 |
| 8 | `det_b` has a box on the item in 80% or more of frames at 0.23 to 0.5 m and 60 to 90% at 0.5 to 1.3 m | 100% and 99.9% | **Wrong**: better than the band |
| 9 | Direction from its box within 1 degree in 90% of found frames | 99.3% | **Right** |
| 10 | Distance by the walk-up's rule reads 0 to 25 mm short of the stand-in's clean reading, median | 20 mm **long** (median); 97 mm long at 0.5 to 0.8 m, 224 mm at 0.8 to 1.3 m | **Wrong**, the other way |
| 11 | Fewer than 0.5 false boxes a frame | 0.004 (17 in 4,404 frames) | **Right** |

Seven right and four wrong. 8 missed on the good side and 7 by one try of 576. 2 and 10 matter: the late walks
stand lower than I thought, and the detector's distance errs the other way from what I expected, for a reason
below.

## Each late walk's own lens height and pace

0110's method (training orb backup `pace.py`): on the model robot with the model's numbers, 32 recorded walk-ups; the
body's height while walking, and the distance walked over the distance asked from the last frame to the stop.

| Walk | Body walking | Lens by 0110's rule (body + 31.5) | Lens, true height walking | Pace, model robot | Pace, off-model robots on time | Pace, off-model, 0.1 s late |
|---|---|---|---|---|---|---|
| walk C | 61.6 mm | 93.1 mm (taken as 93.5) | 91.8 mm | 1.230 | 1.03 | 0.87 |
| `walk_late_crawl_a2` at 1,000 | 59.3 | 90.8 | 91.0 | 1.110 | 1.06 | 0.93 |
| `walk_late_crawl_f` at 2,000 | 59.2 | 90.7 | 89.3 | 1.141 | 1.09 | 1.00 |

Walk C measured again in the new folder gives 0110's recording to the step (61.6 mm, 159 mm walked for 129 asked).
The off-model columns are 32 robots each, from recordings with the numbers each walk-up took; their spread is wide
(walk C on time: 0.81 to 1.18, 10th to 90th).

**The two late walks carry the body 2.3 mm lower than walk C and walk 7 to 10% less far for what they ask.** And on
every walk the off-model robots walk less far for what they ask than the model robot: 1.0 to 1.1 on time, 0.9 to 1.0
at 0.1 s late. A pace measured on one robot is not another's.

### The walk-up and the grab with each walk's own numbers

1,024 off-model robots. Reaches: the item within 50 mm ahead and 25 mm to the side of where the robot believes it.
Then the kept late grab (`grab_site_blind_reach_late_d`) from where each stopped: picked up / held to the end / fell, %.

| Walk, readings | Numbers taken | Reaches | Within 30 / 15 mm | Item truly in the grab's start box | Off ahead, mean | Kept late grab after |
|---|---|---|---|---|---|---|
| `a2`, on time | walk C's (0126) | 94.0% | 69.3% | 86.7% | -8.7 mm | 90.9 / 87.3 / 3.1 |
| `a2`, on time | its own | 93.1% | 68.5% | 92.4% | -1.9 | **85.7 / 83.3 / 5.2** |
| `a2`, 0.1 s late | walk C's | 98.9% | 70.0% | 63.8% | -21.4 | 89.3 / 83.4 / 5.6 |
| `a2`, 0.1 s late | its own | 98.7% | 76.5% | 79.3% | -16.2 | 89.8 / 85.0 / 4.9 |
| `f`, on time | walk C's (0130) | 81.5% | 56.2% | 88.6% | -2.4 | 80.8 / 78.3 / 8.3 |
| `f`, on time | its own | 79.8% | 54.9% | 88.0% | +0.3 | 78.4 / 75.4 / 10.5 |
| `f`, 0.1 s late | walk C's | 97.7% | 80.1% | 86.2% | -14.0 | 89.5 / 83.2 / 6.6 |
| `f`, 0.1 s late | its own | 97.6% | 80.3% | 89.2% | -11.6 | 88.7 / 81.7 / 6.6 |

- **By 0137's rule walk C's numbers serve both late walks.** Their own numbers gain nothing in the walk-up (0.1 to
  1.7 points fewer reach) and the grab after them picks up 0.5 points more once and 0.8 to 5.2 fewer three times.
- **Own numbers put the robot's belief nearer the truth** (`a2` on time: off ahead -1.9 mm against -8.7; within
  30 / 15 mm at 0.1 s late: 76.5% against 70.0%), **and the grab does worse after it.** Looked at by where the item
  truly was: after `a2`'s walk-up on time the kept late grab holds 63% of items 109 to 141 mm ahead of the body and
  87 to 93% further out; with walk C's numbers the nearest third starts at 121 mm and holds 80%. Taking the robot to
  walk less far, it stops nearer the item, and this grab is worse with the item near. Walk C's 1.23 overstates the
  late walks' pace, which happens to stop them a few millimetres further back, where the grab is better.
- So the number to fit is not the walk's pace alone but where the walk-up should stop for the grab after it.
  `--stop_ahead` (145 mm) was set for walk C and never tried for another value. That is a test, not training, and
  is proposed below.

## The stand, with its numbers

96 off-model robots a cell, 20 s. Lowest body height while standing, after the first second; the line is 60.9 mm
(85% of 71.7). Distance is where the body ends from where it began; the line is 100 mm (300 mm shoved).

| Walk | Readings | Stands / shoved, of 96 | Failed on height alone | On distance | Lowest height, 10th / median / 90th | Mean height, median | Moved, median / 90th / most |
|---|---|---|---|---|---|---|---|
| walk C | on time | 80 / 76 | 16 / 20 | 0 / 0 | 60.1 / 62.0 / 62.8 mm | 62.5 mm | 5 / 12 / 23 mm (shoved: 61) |
| walk C | 0.1 s late | 78 / 72 | 18 / 24 | 0 / 0 | 59.9 / 62.0 / 62.6 | 62.6 | 5 / 12 / 22 (45) |
| `a2` | on time | 71 / 68 | 25 / 28 | 0 / 0 | 60.5 / 61.3 / 61.8 | 61.5 | 5 / 9 / 14 (14) |
| `a2` | 0.1 s late | 67 / 63 | 29 / 33 | 0 / 0 | 60.3 / 61.2 / 61.8 | 61.4 | 5 / 9 / 12 (15) |
| `f` | on time | 36 / 33 | 59 / 63 | **1** / 0 | 59.6 / 60.8 / 61.4 | 60.9 | 4 / 8 / **126** (10) |
| `f` | 0.1 s late | 35 / 34 | 61 / 62 | 0 / 0 | 60.0 / 60.8 / 61.3 | 61.0 | 4 / 7 / 11 (11) |

- **No robot fell. Every failure of walk C and `a2` is a body under the height line,** by a millimetre or two;
  none moved more than 23 mm unshoved. 0130's correction holds on time as well as late.
- **One `f` robot of 96 on time did creep:** seed 1 crouched to 56.5 mm on average, 6.6° tilted, and slid 126 mm to
  its left in 20 s. It is the only try of 576 past the distance line. `f` is the slow-bus name; on time it is the
  walk that stands lowest and now the only one seen to drift.
- Each walk's median height is the same on time and late, to 0.1 mm. How low a walk stands is the walk's, not the
  bus's.

## The trained detector on the lens's pictures of 128 recorded walk-ups

`vision/replay_walkup.py` on four sets of 32 recorded walk-ups: session c's walk C on the model robot and on
off-model robots, on time (`dev/c3/approach_fitted`, `approach_fitted_real`), and this note's walk C and `a2` at 0.1 s
late. 4,404 frames, one every 0.1 s while the item was in the picture. One room per try, with walls 1.5 to 4.2 m off,
a floor no training picture has, and nothing else on it: one 25 mm block of a colour `render_items.py` gives blocks.
`det_b` is `latest_ckpt.pth`, `949fa61e1e30e7aa`, 0106's.

| Item from the lens | Frames | `det_b` has a box on it | Direction within 1° | Distance by the walk-up's rule, off: 10th / median / 90th | With the lens's true pose: median, 90% within | The stand-in, off: 10th / median / 90th |
|---|---|---|---|---|---|---|
| 0.23 to 0.5 m | 2,538 | 100.0% | 98.8% | -27 / +14 / +120 mm | -15 mm, 18 mm | -12 / +7 / +37 mm |
| 0.5 to 0.8 m | 1,200 | 100.0% | 100% | -69 / +108 / +597 | -15, 20 | -49 / +23 / +119 |
| 0.8 to 1.3 m | 666 | 99.7% | 100% | -119 / +245 / +1,918 | -14, 24 | -99 / +46 / +250 |

Off is the reading minus the truth, ahead of the body. The walk-up's rule reads the box as the walk-up reads the
stand-in: direction from the box's middle, distance from the bottom edge with the lens taken as level and 93.5 mm
up. The true pose is test_detector.py's: the lens's height and tilt known exactly.

- **`det_b` finds the block in every frame but two (both past 1 m) and puts a false box in 17 of 4,404 frames.**
  The stand-in loses 2 frames in 10. On this one block on a bare floor, finding it is not what limits the walk-up.
  0106's harder pictures (many items, furniture, photos) found 84 to 92% of blocks; this test is the easy case.
- **Its direction is as good as the stand-in's:** 0.1° at the median, within 1° in 99.3% of frames.
- **Its distance is as good as the lens's pose is known.** With the true pose it reads 15 mm short at every range
  (the box's bottom edge is the block's near side, 12.5 mm nearer than its middle) and is inside the stand-in's
  error band in 100% of frames past 0.5 m. Taking the lens as level, it reads long, and more the further: a
  median 25 cm long past 0.8 m, worst for walk C at 0.1 s late (median +89 mm over all its frames, against +10 mm
  on time), whose body rocks most.
- **The stand-in quietly assumes the robot knows its own tilt to within 1 degree** (it reads the angle under the
  true horizon and adds up to 1 degree of error). A body that bows and rocks while walking moves the picture's
  horizon by more than that. 0106 found the same on still pictures: distance needs the tilt.
- **By 0137's rule the stand-in is not fair to the walk-up as the walk-up reads a box now:** found 99.9% (rule 70%)
  and direction inside, but distance inside the stand-in's band in 60% of frames (rule 80%). With the true pose,
  81% (66% under 0.5 m, where the 15 mm bias is wider than the stand-in's band, and 100% beyond). So the session's
  walk-up numbers hold for a robot that reads its tilt from the motion sensor while it walks, and overrate one
  that takes the lens as level. Not measured: how well the motion sensor gives the tilt while walking.

## Recordings and clips

The recorded walk-ups of this note (32 tries each, `poses.npz` and `episodes.json`) are on Drive with the tests, in
`runs/dev/2026-12-19_session_d_e1`. The clips are listed in `SESSION-2026-12-d.md`.

## Proposals (tests only, not run)

1. The walk-up's stop point for each walk and grab pair: `--stop_ahead` at 145, 155 and 165 mm with each walk's
   own numbers and with walk C's, then the kept late grab and the Late8 grab. The grab holds 63% of items nearest
   the body and about 90% of those 30 mm further out.
2. The walk-up with `det_b`'s errors in place of the stand-in's: in `check_approach.py`, the distance read with the
   lens's tilt from the body's pose plus a motion-sensor error (0.5, 1 and 2 degrees), and the 15 mm near-side
   bias; with walk C, `a2` and `f`, then the grab. This says how well the motion sensor must give the tilt.
3. The same replay with the clutter of `render_items.py` (furniture, other things, rugs) and the round items, so
   finding the item is tested where it is hard.

Nothing here is a product claim.
