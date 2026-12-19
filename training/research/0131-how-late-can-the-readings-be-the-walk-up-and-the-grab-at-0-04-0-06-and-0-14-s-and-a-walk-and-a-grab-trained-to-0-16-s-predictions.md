# 0131 · How late can the readings be: the walk-up and the grab at 0.04, 0.06 and 0.14 s; and a walk and a grab trained to 0.16 s; predictions

19 December 2026, 02:58 UTC. Instance 64350780, session 2026-12-d. Written after wave d9 (0129) was read at 02:50
UTC and before any run or test below; d9's results are 0130. The GPU had been idle since 02:41 UTC.

## Why

- **The time the board takes to read 15 servos is not known.** 0.1 s is my inference from the owner's bring-up log
  (about 7 ms a read on a Mac). Everything late has been tested at 0, 2 and 5 control steps (0, 0.04, 0.1 s) and
  trained to 5. The walk-up and the grab after it have been tested only on time and at 5.
- **Between on time and 0.1 s the two slow-bus walks differ.** `walk_late_crawl_a2` reaches the item in 94.0% of
  walk-ups on time and 98.9% at five steps late; `walk_late_crawl_f` (which holds the slow-bus name, 0130) in 81.5%
  and 97.7%. Walk C: 82.8% and 48.4%. Where each crosses is what a measured bus time would be read against.
- **Past 0.1 s nothing is known.** The late readings can be up to 8 steps old in the code (`LATE_MOST`).
- 0129's stand was built on a wrong reading (0130): this wave does not go on with it.

## Code

New tasks `...-Calm-Exact-Late8-Crawl` and `Scorbi-Grab-Site-Blind-Reach-Late8`: the `-Late-Crawl` walk task and the
`-Late` grab task with every try 0 to 8 steps late (they have 0 to 5).

## Tests (no training)

- Walk-ups as 0129's (1,024 off-model robots, lens 93.5 mm, pace 1.23), every robot 2, 3 and 7 steps late, with
  walk C at 1,000, `walk_late_crawl_a2` at its 1,000 and `walk_late_crawl_f` at 2,000; then
  `grab_site_blind_reach_late_d` at the same lateness from where each stopped.
- The tolerance test (of 736) at 3 and 7 steps late for `a2` and `f`, and at 7 for walk C.
- The kept late grab on the boxes at 3 and 7 steps late (it has 0 and 5); `late_d2` and `late_d3` at 7.
- `a2`, `f` and `walk_late_crawl_b` exported to ONNX. No prediction.

## Runs

| Run | Task | From | Updates, seed |
|---|---|---|---|
| `walk_late8_crawl_a3` | `...-Late8-Crawl` | `walk_late_crawl_a2` at its 1,000 | 1,000, seed 1 |
| `grab_site_blind_reach_late8_d` | `Scorbi-Grab-Site-Blind-Reach-Late8` | `grab_site_blind_reach_late_d` at 1,000 | 1,000, seed 1 |

The walk's control is `walk_late_crawl_a3` (0129: the same start and seed, 1,000 more in `-Late-Crawl`), tested here
at 7 steps as well. The grab's controls are `late_d2` (seed 1) and `late_d3` (seed 2) of 0119 and 0122. The walk is
tested as 0122's walks, at 7 steps late, and in the walk-up at 5 and 7 steps with the grab after it. The grab is
tested on the boxes at 0, 5 and 7 steps late and in the tolerance reach test.

## Predictions

"Reaches" is the share of walk-ups that stop with the item within 50 and 25 mm of where the robot believes it is.

| Prediction | How sure |
|---|---|
| Walk C reaches 70% or more at two steps late (on time 82.8%, at five 48.4%). | 55% |
| Walk C reaches under 70% at three steps late. | 55% |
| `a2` reaches 94% or more at two and at three steps late. | 65% |
| `f` reaches under 94% at two steps late. | 55% |
| `f` reaches 94% or more at three steps late. | 50% |
| At seven steps late `a2` reaches 85% or more. | 45% |
| At seven steps late `f` reaches 85% or more. | 45% |
| At seven steps late walk C reaches under 35%. | 65% |
| `a2` passes 450 or more of 736 in the tolerance test at seven steps late (581 at five). | 50% |
| The kept late grab holds 80% or more of the boxes at seven steps late (90% at five). | 50% |
| It falls in 8% of tries or more at seven steps late (its two controls at five: 5 and 6%). | 55% |
| After `a2`'s walk-up at seven steps late the grab picks up 80% or more (89.3% at five). | 40% |
| `walk_late8_crawl_a3` passes 40 or more over its control `walk_late_crawl_a3` at seven steps late. | 55% |
| It passes at least as many of `site_crawl2` as the control (432 of 512). | 45% |
| It keeps all 736 on the nominal flat floor (the control: 736). | 45% |
| `grab_site_blind_reach_late8_d` holds 85% or more of the boxes at seven steps late. | 50% |
| It holds within 3 points of the mean of its two controls in the tolerance reach test (92.5 and 90.0%). | 55% |
| No walk falls in any flat test. | 80% |

**What would count as wrong.** If at seven steps late `a2`'s walk-up, the grab after it and the kept grab alone are
within five points of what they are at five steps, 0.14 s is already covered and the two runs were not needed. If the
two runs are no better at seven steps than what they started from, lateness past 0.1 s is not something a network
without memory can be trained out of this way, and a board that slow needs its servos read in one request.

**Keeper rules, before the read.**
- Nothing kept or named for a bus up to 0.1 s changes in this wave: walk C, `walk_late_crawl_b` beside it,
  `walk_late_crawl_f` at 2,000 named for a slow bus, `grab_site_blind_reach_late_d`.
- The results note gives one table for the build: for readings 0, 2, 3, 5 and 7 steps late, each of walk C, `a2` and
  `f` with its walk-up and the grab after it. It names, for each lateness, the walk after which the grab picks up
  most; a lead of under two points goes to the walk earlier in that list.
- `walk_late8_crawl_a3` is named "for a bus near 0.15 s" only if at seven steps late it passes 40 or more over
  `a2` in the tolerance test, its walk-up reaches 90% or more and the grab after it picks up 85% or more.
- `grab_site_blind_reach_late8_d` is named the same way only if at seven steps late it holds 5 points more of the
  boxes than the kept late grab and holds within 3 points of it in the tolerance reach test.
- Each would be one run, "not repeated".
