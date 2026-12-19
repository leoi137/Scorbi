# 0128 · The late-crawl walk trained to 2,000 meets the slow-bus rule; two of four new seeds are good, three of seven in all, and the recipe is not found; results

19 December 2026, 01:11 UTC. Instance 64350780, session 2026-12-d. Predictions: 0127. Code `92fa682` in
`/workspace/Scorbi_d6`. The wave ran from 20:59 to 23:44 UTC on the 18th; the GPU was then idle until 01:09 UTC, 85
minutes, because I had scheduled the read for 01:05. The wave was first read at 00:49 UTC.

0129 (the next wave's predictions) was written and committed at 01:09 UTC, after this wave was read and before this
note.

## The walks at 2,000 in the walk-up, readings 0.1 s late

As 0126's table: 1,024 off-model robots, lens taken as 93.5 mm, pace 1.23, then `grab_site_blind_reach_late_d` from
where each stopped with the same lateness: picked up / held / fell, in %. In brackets the same walk at 1,000.

| Walk at 2,000 | Readings | Within 50 and 25 mm | Within 30 and 15 | In the grab's start box | Off ahead: mean, sd | Side, 95% under | Grab after |
|---|---|---|---|---|---|---|---|
| `walk_late_crawl_a2` | 0.1 s late | 98.9% (97.6) | 70% | 64% | -21, 11 mm | 18 mm | 89.3 / 83.4 / 5.6 |
| `walk_late_crawl_a2` | on time | 94.0% | 69% | 87% | -9, 14 mm | 26 mm | 90.9 / 87.3 / 3.1 |
| `walk_late_crawl_b2` | 0.1 s late | 81.0% (98.8) | 44% | 91% | -6, 11 mm | 34 mm | 84.9 / 79.3 / 9.0 |
| `walk_late_crawl_c2` | 0.1 s late | 72.0% (43.5) | 31% | 91% | -5, 10 mm | 34 mm | 85.7 / 80.7 / 7.6 |
| `walk_late_b2` (control) | 0.1 s late | 87.7% (94.0) | 56% | 79% | -16, 11 mm | 31 mm | 90.8 / 84.7 / 4.7 |

- **`walk_late_crawl_a2` reaches the item in 99% of walk-ups at 0.1 s late and in 94% on time**, and the grab after
  it picks up 89 and 91%. On time it is the best chain measured: 91% picked up, 87% held, 3% falls (walk C on time:
  89, 86, 3).
- **Training on moved the other walks' walk-ups both ways**: seed 2 from 99 to 81%, seed 3 from 44 to 72%, the
  control from 94 to 88%. What moves is the miss to the side (19 to 34 mm, 44 to 34, 26 to 31).
- **The grab does not follow the walk-up closely.** After the control's 88% it picks up 91%; after `a2`'s 99%, 89%.
  `a2` stops 21 mm short and only 64% of its items are in the grab's start box.

## `walk_late_crawl_a2` and the control on three times the test robots

96 robots a command, passed: `walk_late_crawl_a2` 1,789 of 2,208 at five steps late (81%; on 32: 79%) and 1,501 of
1,536 in `site_crawl2` (98%; 98%). `walk_late_b2` 1,981 (90%; 89%) and 1,323 (86%; 87%).

## Four more seeds, 2,000 updates from walk C in one run

Passed. "Good" is 0127's: 414 or more at five steps late, 463 or more in `site_crawl2`, 672 or more on the nominal
flat floor.

| Walk | Updates | 5 steps late, of 736 | On time | Crawl there at 5 steps, of 512 | Nominal flat, of 736 | `site_crawl2`, of 512 | Stand at 5 steps, of 32 | House falls, of 4,096 | Good |
|---|---|---|---|---|---|---|---|---|---|
| `walk_late_crawl_d` (seed 4) | 1,000 | 547 | 675 | 424 | 736 | 509 | 19 | 913 | |
| | 2,000 | 612 | 667 | 428 | 652 | 479 | 21 | 1,259 | no: the flat floor |
| `walk_late_crawl_e` (seed 5) | 1,000 | 537 | 656 | 413 | 640 | 448 | 27 | 793 | |
| | 2,000 | 568 | 665 | 450 | 640 | 476 | 23 | 843 | no: the flat floor |
| `walk_late_crawl_f` (seed 6) | 1,000 | 534 | 645 | 429 | 704 | 448 | 13 | 1,013 | |
| | 2,000 | 613 | 656 | 459 | 736 | 512 | 11 | 1,413 | **yes** |
| `walk_late_crawl_g` (seed 7) | 1,000 | 554 | 662 | 413 | 704 | 413 | 19 | 937 | |
| | 2,000 | 581 | 632 | 417 | 717 | 503 | 8 | 1,135 | **yes** |
| `a2` / `b2` / `c2` (0126) | 2,000 | 581 / 607 / 623 | 682 / 651 / 663 | 448 / 436 / 430 | 736 / 640 / 640 | 500 / 492 / 470 | 20 / 15 / 14 | 913 / 952 / 947 | yes / no / no |
| walk C | | 264 | 693 | 157 | 736 | 493 | 26 | 715 | |

- **Two of the four are good at 2,000, three of the seven in all.** `walk_late_crawl_f` passes every one of the
  website's 512 slow commands and all 736 on the nominal flat floor, and 613 at 0.1 s late.
- **The four that are not good all fail the same thing**: 0.7 and 0.8 mph forward on the model robot (seed 4 passes
  1 and 2 of 32, the others none), as 0126 found.
- **It comes and goes during a run.** Seed 4 had all 736 at 1,000 and 509 slow commands, and lost both by 2,000
  (652, 479). Seed 6 failed backward at 0.7 mph at 1,000 and has everything at 2,000. A walk picked at one
  checkpoint says little about the next.
- **The slow commands are 470 or more in all seven at 2,000**; at 1,000 they were 413 to 509.
- **The good ones stand worst.** Told to stand for 20 s at 0.1 s late, seed 6 stays within 10 cm in 11 of 32 tries
  and seed 7 in 8 (walk C: 26). On time: 13 and 9. They do not fall; they creep away.
- **They fall more in the house**: 843 to 1,413 of 4,096 at 2,000 (walk C: 715), and more at 2,000 than at 1,000 in
  every seed.
- No fall on a flat floor in any test.

## Kept, by the rules of 0127 written before the read

- **Walk C stays the walk. `walk_late_crawl_b` at 1,000 stays kept beside it.**
- **The slow-bus name went to `walk_late_crawl_a2`**: on 96 robots 1,789 of 2,208 at five steps late (the rule:
  1,758) and 1,501 of 1,536 in `site_crawl2` (1,272); walk-up 98.9% (94%); the grab after it 89.3% (88%).
- **And from it to `walk_late_crawl_f` at 2,000, "walk-up not tested"**: on 32 robots 613 at five steps late (586),
  512 in `site_crawl2` (424, and more than `a2`'s 500), 736 on the nominal flat floor (672). `walk_late_crawl_g`
  does not take it: 581 at five steps late.
- I think the second step is a poor one and the rule stands as written: `a2` has its walk-up, its 96 robots and a
  stand of 20 of 32; `f` has none of the first two and stands in 11. 0129 tests `f` on all of it and gives the name
  back to `a2` if `f` misses.
- **The recipe does not count as found**: three of seven seeds good at 2,000, where the rule asked four.

## Predictions of 0127

| Prediction | How sure | Result |
|---|---|---|
| At least one of the four new seeds is good at 2,000. | 65% | **Right.** Two. |
| Two or more are. | 30% | **Right.** |
| At least two of the four pass none of 32 at 0.8 mph forward on the model robot at 2,000. | 60% | **Wrong.** One passes none; seed 4 passes 2. |
| All four pass 463 or more of `site_crawl2` at 2,000. | 50% | **Right.** 479, 476, 512, 503. |
| All four pass 560 or more at five steps late at 2,000. | 65% | **Right.** 612, 568, 613, 581. |
| Every one of the four passes more of `site_crawl2` at 2,000 than at 1,000. | 55% | **Wrong.** Seed 4: 509 to 479. |
| `walk_late_crawl_a2`'s walk-up at five steps late: 95% or more. | 60% | **Right.** 98.9%. |
| The kept late grab after it picks up 89% or more. | 50% | **Right.** 89.3%. |
| `walk_late_crawl_c2`'s walk-up at five steps late is still under 70%. | 55% | **Wrong.** 72.0%. |
| On 96 robots `a2` passes 1,758 or more of 2,208 at five steps late. | 40% | **Right.** 1,789. |
| On 96 robots it passes 1,440 or more of 1,536 in `site_crawl2`. | 60% | **Right.** 1,501. |
| No walk falls in any flat test. | 80% | **Right.** |

Nine right, three wrong. "What would count as wrong" is not met: two of the four new seeds are good, and `a2`'s
walk-up is 99%.

## What this changes for the build

- For a board that reads its 15 servos in about 0.1 s there is now a walk that keeps the website's slow commands
  and the fast walk, and fetches as well as walk C does on a fast bus: simulated, 89% picked up after the walk-up.
- It is three runs of seven that come out so, it has to be picked by test, and it does not stand still: the
  robot's software would have to hold the pose when the command is zero until 0129 says otherwise.
- On a fast bus `a2` on time is no worse than walk C in the walk-up and the grab (94% and 91% against 83% and 89%),
  and loses 11 of 693 commands on off-model robots. Walk C is still the walk for the website and for a fast bus.

## Not known

- `walk_late_crawl_f` and `_g` in the walk-up and on 96 robots; whether a cost on creeping gives a stand: 0129.
- Why the fast walk straight ahead comes and goes on the model robot during training with late readings.
- Why the house falls rise with training on. The house test is the model robot on time.
- Whether the seeds of 0122 and 0125, trained in two runs of 1,000, differ from these, trained in one of 2,000:
  one good of three against two of four says nothing either way.
