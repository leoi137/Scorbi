# 0122 · The late walk with half its commands a crawl; the walk-up and the grab with readings 0.1 s late; and the trained-on grab again; predictions

18 December 2026, 16:26 UTC. Instance 64350780, session 2026-12-d. Written after 0119's grabs and the late walks'
`site_crawl2` at each checkpoint were read at 16:16 UTC, and before any run or test below. 0119's last tests (the
late walks' checkpoints 200 to 750 in the tolerance test) were still running; its results are the next note.

## Why

- **The late walk gives up a fifth of the crawl, at every checkpoint read so far.** `site_crawl2` of 512, at 100,
  200, 300, 500, 750 and 1,000 updates: `walk_late_a` 463, 412, 395, 330, 352, 408; `walk_late_b` 416, 421, 410, 361,
  352, 384 (walk C: 493). 0119 said what to try if no checkpoint keeps the slow commands: the task with more slow
  commands in it. On time, 35 commands in 100 a crawl moved walk C from 493 to 500 (0103, one seed).
- **The walk-up has only been measured on time.** With readings on time, off-model robots stop with the item within
  50 mm ahead and 25 to the side in 83% of tries (0110), and the grab after it picks up 89% (0113). Walk C passes 264
  of 736 commands with readings 0.1 s late, but the walk-up is steered by the detector ten times a second, so a walk
  that follows late may still arrive.
- **The control of 0119 beat the grab it started from, once.** `grab_site_blind_reach_late_d2` (the kept late grab,
  1,000 more updates in its own task) holds 92% of the boxes in the tolerance test and 88% at five steps late; the
  kept grab holds 90 and 90. One run.

## Code

- New task `...-Calm-Exact-Late-Crawl`: the walk's `-Late` task with `rel_crawl_envs` 0.5 (it was 0.2).
- `check_approach.py --late`, as `evaluate.py` and `check_grab.py` have it.

## Tests (no training)

Walk-ups of 1,024 off-model robots (`...-Calm-Exact-Real`, `--as_trained`), lens taken as 93.5 mm up and the pace as
1.23 walked for each metre asked (walk C's fit, 0110), then `grab_site_blind_reach_late_d` at 1,000 started from
where each stopped (`Scorbi-Grab-Site-Blind-Reach-Late`, the same lateness):

| Walk | Readings in the walk-up and the grab |
|---|---|
| walk C | on time (the stop of 0111 is used again), 5 steps late |
| `walk_late_b` at 1,000 | on time, 5 steps late; and 5 steps late with the pace taken as 1.0 |

The robot that grabs is not the robot that walked up: each test draws its own off-model robots, as in 0113.

## Runs

| Run | Task | From | Updates, seed |
|---|---|---|---|
| `walk_late_crawl_a` | `...-Calm-Exact-Late-Crawl` | walk C at 1,000 | 1,000, seed 1 |
| `walk_late_crawl_b` | the same | the same | 1,000, seed 2 |
| `walk_late_crawl_c` | the same | the same | 1,000, seed 3 |
| `grab_site_blind_reach_late_d3` | `Scorbi-Grab-Site-Blind-Reach-Late` | `grab_site_blind_reach_late_d` at 1,000 | 1,000, seed 2 |

The control for the crawl's share is `walk_late_a` and `_b` (0117): the same task, start and seeds 1 and 2 with 20
commands in 100 a crawl. The walks are tested as those were. The grab is tested as 0119's.

## Predictions

"Passes" is of 736 in the tolerance test at five steps late, or of 512 in `site_crawl2` on the model robot on time.

| Prediction | How sure |
|---|---|
| `walk_late_crawl_a` and `_b` each pass more of `site_crawl2` than the late walk of their seed (408, 384). | 60% |
| At least one of the three passes 463 or more of `site_crawl2` (0117's line). | 30% |
| All three pass 550 or more at five steps late (the late walks: 584, 606). | 60% |
| None falls in any flat test. | 80% |
| Walk C's walk-up at five steps late: every robot still stops, and under 60% stop with the item within 50 and 25 mm (on time: 83%). | 60% |
| `walk_late_b`'s walk-up at five steps late: 70% or more within 50 and 25 mm, with one of the two paces. | 50% |
| `walk_late_b`'s walk-up on time is within 5 points of walk C's 83%, with one of the two paces. | 50% |
| The best walk-up at five steps late, then the kept grab at five steps late: 80% or more picked up (on time: 89%). | 45% |
| `grab_site_blind_reach_late_d3` holds 92% or more of the boxes in the tolerance test (the control: 92%; the kept grab: 90%). | 35% |
| It holds 88% or more at five steps late. | 45% |

**What would count as wrong.** If none of the three walks passes more of `site_crawl2` than 408, the crawl is not
lost for want of crawl commands: a robot that reads 0.1 s late cannot hold a speed of 0.02 m/s without memory, and
the answer is a faster read of the bus or a network given its last few readings. If walk C's walk-up at five steps
late is as good as on time, the late walk is not needed for fetching at all.

**Keeper rules, before the read.**
- Walk C stays the walk. A late-crawl walk is kept beside it by 0117's rule: 414 or more at five steps late and 463
  or more in `site_crawl2`. It is three seeds of one recipe, so the recipe counts as found only if two of the three
  meet it.
- The walk named for a bus near 0.1 s changes from `walk_late_b` only to a run that passes 586 or more at five steps
  late and 424 or more in `site_crawl2`.
- The kept blind grab changes only if `late_d3` repeats the control: both `late_d2` and `late_d3` hold 91% or more
  in the tolerance test and 88% or more at five steps late. Then the one that holds more at five steps late is kept.
  Otherwise `grab_site_blind_reach_late_d` stays.
