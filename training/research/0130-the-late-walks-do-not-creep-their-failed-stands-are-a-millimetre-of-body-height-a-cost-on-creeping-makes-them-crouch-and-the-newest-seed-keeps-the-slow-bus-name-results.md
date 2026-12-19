# 0130 · The late walks do not creep: their failed stands are a millimetre of body height; a cost on creeping makes them crouch; and the newest seed keeps the slow-bus name; results

19 December 2026, 03:01 UTC. Instance 64350780, session 2026-12-d. Predictions: 0129. Code `f528a77` in
`/workspace/Scorbi_d9`. The wave ran from 01:09 to 02:41 UTC; the GPU was then idle until 02:59 UTC, when 0131's
wave started. 0131 was written and committed at 02:58 UTC, after this wave was read and before this note.

## A correction first

**0128 and 0129 say the late walks "creep away" when told to stand. They do not.** I read the test's label
("wander") and its rule (pass if the body ends under 10 cm from where it began, stays upright and level) and wrote
the first without looking at which part failed. Looked at now, in the nine walks of the 96-robot stand test below:

- No robot told to stand ends more than 26 mm from where it began; the median is 4 to 7 mm in 20 s.
- Every failed stand has a lowest body height at or under 60.9 mm and every passed one at or over it. 60.9 mm is the
  test's "upright" line: 85% of 71.7 mm (`evaluate.py`). Walk C carries the body at 62.0 mm on these robots, a
  millimetre over the line; the late walks carry it at 60.7 to 61.3 mm.

So what 0121, 0126 and 0128 counted as standing worse is a body about one millimetre lower, measured against a line
that happens to lie there. Wrong in those notes, and left as written there:

- 0128: "They do not fall; they creep away", "stays within 10 cm in 11 of 32 tries", and for the build "it does not
  stand still: the robot's software would have to hold the pose". None of that is so.
- 0129: the first two bullets of "Why", and the reward term built on them.
- 0121 "Not known" guessed a slow drift. It is the height.
- The two stand commands are 64 of the 736 tries in every tolerance count. At five steps late walk C passes 50 of
  them, `walk_late_crawl_a2` 41 and `walk_late_crawl_f` 24. `a2`'s 581, which missed 0125's line of 586 by 5, lost
  23 tries to this millimetre.

## The stand on 96 robots, five steps late

Off-model robots (`...-Calm-Exact-Real`), 20 s told to stand; "shoved" is the same with a shove. Body height is the
lowest of the try. No robot fell.

| Walk | Stands, of 96 | Shoved, of 96 | Lowest body height: 10th percentile / median / 90th | Furthest any ends from its start | Tilt, median |
|---|---|---|---|---|---|
| walk C | 78 | 72 | 59.9 / 62.0 / 62.6 mm | 22 mm | 2.7° |
| `walk_late_b` at 1,000 | 58 | 69 | 60.5 / 61.1 / 61.6 | 11 | |
| `walk_late_crawl_a2` | 67 | 63 | 60.3 / 61.2 / 61.8 | 12 | 2.7° |
| `walk_late_crawl_f` at 2,000 | 35 | 34 | 60.0 / 60.8 / 61.3 | 11 | 2.5° |
| `walk_late_crawl_g` at 2,000 | 29 | 30 | 60.0 / 60.7 / 61.2 | 11 | |
| `walk_late_crawl_a3` (control) | 65 | 60 | 60.2 / 61.3 / 62.0 | 16 | 3.2° |
| `walk_late_crawl_still_a3` | 0 | 0 | 52.1 / 52.5 / 52.9 | 26 | 5.7° |
| `walk_late_crawl_f3` (control) | 6 | 13 | 59.8 / 60.4 / 60.9 | 9 | 2.3° |
| `walk_late_crawl_still_f3` | 0 | 0 | 53.4 / 53.8 / 54.3 | 16 | 4.2° |

- **A cost on creeping makes the walk crouch.** Both Still runs stand 7 to 9 mm lower than the walk they started
  from, tilted 4 to 6 degrees, in every one of 96 robots, and on the model robot as well. They moved no less: there
  was nothing to move less.

## The four runs, 3,000 updates since walk C

Passed, with the walk each started from. The walk-up is at five steps late (1,024 off-model robots, pace 1.23),
then `grab_site_blind_reach_late_d`: picked up / held / fell, in %.

| Walk | 5 steps late, of 736 | On time | Crawl there at 5 steps, of 512 | Nominal flat, of 736 | `site_crawl2`, of 512 | Stop, of 384 | House falls, of 4,096 | Walk-up within 50 and 25 mm | Grab after |
|---|---|---|---|---|---|---|---|---|---|
| `walk_late_crawl_a2` (start) | 581 | 682 | 448 | 736 | 500 | 384 | 913 | 98.9% | 89.3 / 83.4 / 5.6 |
| `walk_late_crawl_a3` (control) | 604 | 652 | 428 | 736 | 432 | 384 | 1,398 | 97.3% | 90.4 / 83.3 / 5.2 |
| `walk_late_crawl_still_a3` | 579 | 636 | 433 | 608 | 480 | 384 | 1,422 | 78.7% | 91.3 / 83.7 / 5.1 |
| `walk_late_crawl_f` at 2,000 (start) | 613 | 656 | 459 | 736 | 512 | 384 | 1,413 | 97.7% | 89.5 / 83.2 / 6.6 |
| `walk_late_crawl_f3` (control) | 642 | 638 | 430 | 608 | 484 | 371 | 1,006 | 97.4% | 90.7 / 84.7 / 5.7 |
| `walk_late_crawl_still_f3` | 544 | 627 | 413 | 576 | 512 | 384 | 1,248 | 84.3% | 88.6 / 82.5 / 6.7 |

- **The Still runs are worse than their controls in the walk-up** (79 and 84% against 97%), miss to the side (34 and
  32 mm against 22), and both lose 0.8 mph forward on the model robot; `still_f3` loses 0.7 mph as well.
- **Training on a third thousand costs the controls too.** `a3` loses 68 of `a2`'s 500 slow commands (forward and
  left at 0.02 m/s pass none) and its house falls go from 913 to 1,398. `f3` loses 0.7 and 0.8 mph forward and
  backward at 0.7 mph on the model robot, 28 slow commands, and 13 of the stop test.
- The controls' walk-ups hold (97%) and the grab after every one of the six picks up 89 to 91%.
- No fall on a flat floor in any test.

## `walk_late_crawl_f` and `_g` at 2,000: the walk-up and three times the robots

| Walk | Readings | Within 50 and 25 mm | Within 30 and 15 | In the grab's start box | Off ahead: mean, sd | Side, 95% under | Grab after | 5 steps late, of 2,208 | `site_crawl2`, of 1,536 |
|---|---|---|---|---|---|---|---|---|---|
| `f` | 0.1 s late | 97.7% | 80% | 86% | -14, 10 mm | 20 mm | 89.5 / 83.2 / 6.6 | 1,814 (82%) | 1,536 (all) |
| `f` | on time | 81.5% | 56% | 89% | -2, 14 mm | 38 mm | 80.8 / 78.3 / 8.3 | | |
| `g` | 0.1 s late | 93.5% | 63% | 88% | -13, 10 mm | 26 mm | 86.8 / 79.9 / 7.9 | 1,724 (78%) | 1,519 (99%) |

- **`f` at 0.1 s late is as good as `a2`**: 98% of walk-ups, 89.5% picked up, every one of 1,536 slow tries.
- **On time it is not**: 81.5% of walk-ups and 80.8% picked up, where `a2` has 94.0% and 90.9% (0128). It misses to
  the side, 38 mm.

## Kept, by the rules of 0129 written before the read

- **Walk C stays the walk. `walk_late_crawl_b` at 1,000 stays kept beside it.**
- **`walk_late_crawl_f` at 2,000 keeps the slow-bus name**, its walk-up now tested: 1,814 of 2,208 at five steps
  late (the rule: 1,758), 1,536 of 1,536 in `site_crawl2` (1,272), walk-up 97.7% (94%), the grab after it 89.5%
  (88%).
- No Still run and no control takes anything.
- The rule looked only at 0.1 s late. For a bus whose time is not known, `a2` is the safer of the two: as good late
  and 12 points better in the walk-up on time. 0131 tests both and walk C at 2, 3 and 7 steps and writes the table
  a measured bus time is read against.

## Predictions of 0129

| Prediction | How sure | Result |
|---|---|---|
| On 96 robots walk C stands in 75% or more. | 65% | **Right.** 81%: 78 of 96. |
| `walk_late_crawl_still_a3` stands in 80% or more. | 50% | **Wrong.** None. |
| `walk_late_crawl_still_f3` stands in 80% or more. | 40% | **Wrong.** None. |
| Each Still run stands in 15 points more than its control. | 55% | **Wrong.** 0 against 68% and 6%. |
| Each control stands within 10 points of the walk it started from. | 55% | **Wrong.** `a3` 68% against 70%; `f3` 6% against 36%. |
| Each Still run passes within 15 of its control in `site_crawl2`. | 55% | **Wrong.** 48 and 28 over it. |
| Each Still run passes within 20 of its control at five steps late. | 60% | **Wrong.** 25 and 98 under. |
| Each Still run still passes 380 or more of 384 in the stop test. | 70% | **Right.** 384 and 384. |
| `walk_late_crawl_f`'s walk-up at five steps late: 94% or more. | 50% | **Right.** 97.7%. |
| `walk_late_crawl_g`'s: 90% or more. | 45% | **Right.** 93.5%. |
| The kept late grab after `f`'s walk-up picks up 88% or more. | 45% | **Right.** 89.5%. |
| On 96 robots `f` passes 1,758 or more at five steps late and 1,440 or more in `site_crawl2`. | 55% | **Right.** 1,814 and 1,536. |
| The control `walk_late_crawl_f3` keeps 0.7 and 0.8 mph forward on the model robot. | 50% | **Wrong.** None of 32 each. |
| No walk falls in any flat test. | 80% | **Right.** |

Seven right, seven wrong. "What would count as wrong" is met in its letter (neither Still run stands in more robots
than its control) and what it concludes does not follow: there was no creep to pay the network out of, and nothing
here says the stand belongs in the robot's software.

## What this changes

- The late walks stand where they are told. Nothing about standing needs doing in the robot's software.
- `creep_at_rest` and the `-Late-Crawl-Still` task are not for new runs; the code says so.
- The stand test's line at 60.9 mm sits a millimetre under walk C's own stance on off-model robots. A stand test
  should report height and distance apart. Not changed in this wave: the counts of earlier notes stay comparable.
- 2,000 updates is about the length of this recipe: a third thousand cost both controls.

## Not known

- Why the late walks carry the body a millimetre lower, and whether it matters to the lens: the walk-ups take the
  lens as 93.5 mm up, fitted to walk C.
- Why a cost on a slow mean velocity produces a crouch.
- Why the house falls move by hundreds between checkpoints of one run (913 to 1,398; 1,413 to 1,006).
