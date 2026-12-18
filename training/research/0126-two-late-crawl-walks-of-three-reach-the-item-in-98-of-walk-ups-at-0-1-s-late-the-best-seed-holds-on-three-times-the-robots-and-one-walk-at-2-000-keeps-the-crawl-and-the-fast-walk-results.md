# 0126 · Two late-crawl walks of three reach the item in 98% of walk-ups at 0.1 s late; the best seed holds on three times the robots; one walk at 2,000 keeps the crawl and the fast walk; results

18 December 2026, 21:00 UTC. Instance 64350780, session 2026-12-d. Predictions: 0125 (its header says 19:14 UTC; it
was written and committed at 19:08 UTC, see 0124). Code `92fa682` in `/workspace/Scorbi_d6`. The wave ran from 19:08
to 20:40 UTC; the GPU was then idle until 20:59 UTC, when 0127's wave started.

## The walk-up with a late-crawl walk, readings 0.1 s late

As 0124's table: 1,024 off-model robots, every robot five control steps late, lens taken as 93.5 mm, then
`grab_site_blind_reach_late_d` five steps late from where each stopped: picked up / held / fell, in %.

| Walk at 1,000 | Pace taken | Within 50 and 25 mm | Within 30 and 15 | In the grab's start box | Off ahead: mean, sd | Side, 95% under | Grab after |
|---|---|---|---|---|---|---|---|
| walk C (0124) | 1.23 | 48.4% | 10% | 21% | -18, 39 mm | 78 mm | 83.8 / 77.9 / 7.1 |
| `walk_late_b` (0124) | 1.23 | 94.0% | 69% | 88% | -12, 11 mm | 26 mm | 88.0 / 81.5 / 6.8 |
| `walk_late_crawl_a` | 1.23 | 97.6% | 77% | 86% | -15, 10 mm | 22 mm | 90.7 / 85.0 / 6.5 |
| `walk_late_crawl_a` | 1.0 | 95.4% | 76% | 99% | +7, 12 mm | 24 mm | 87.0 / 82.4 / 8.9 |
| `walk_late_crawl_b` | 1.23 | 98.8% | 86% | 92% | -11, 10 mm | 19 mm | 89.8 / 83.6 / 5.6 |
| `walk_late_crawl_b` | 1.0 | 97.7% | 80% | 99% | +10, 12 mm | 21 mm | 84.3 / 78.0 / 10.0 |
| `walk_late_crawl_c` | 1.23 | 43.5% | 12% | 79% | -8, 12 mm | 44 mm | 84.3 / 78.9 / 8.6 |
| `walk_late_crawl_c` | 1.0 | 35.4% | 9% | 75% | +16, 14 mm | 49 mm | 74.7 / 69.6 / 15.2 |

- **Seeds 1 and 2 reach the item in 98 and 99% of walk-ups at 0.1 s late**, and the grab after them picks up 91 and
  90% and holds 85 and 84%. With readings on time and walk C the same chain gives 89 and 86% (0124).
- **Seed 3 is as bad as walk C late**: 44%. It is not short or long (mean 8 mm, spread 12): it is off to the side,
  44 mm at the 95th percentile against 19 and 22. In the tolerance test and in `site_crawl2` it looked like seed 1
  (569 and 446 against 584 and 441); what it loses there is sideways to the left at 0.02 m/s and the slide to the
  left, 0 of 32 each. Every robot still stops and none falls.
- **Taking the pace as 1.0 is worse after every walk**: the grab picks up 4 to 10 points less and falls more (9 to
  15%), though more items are in its start box. The grab does better 11 to 15 mm short than 7 to 16 mm past.
- The grab falls in 5.6 to 15.2% of tries after these walk-ups (3% after walk C on time).

## On three times the test robots

96 robots a command (the first 32 are the tries of 0122), passed:

| Walk at 1,000 | 5 steps late, of 2,208 | `site_crawl2`, of 1,536 |
|---|---|---|
| `walk_late_crawl_b` | 1,725 (78%; on 32: 77%) | 1,456 (95%; on 32: 95%) |
| `walk_late_crawl_a` | 1,731 (78%; 79%) | 1,352 (88%; 86%) |
| `walk_late_b` | 1,825 (83%; 82%) | 1,152 (75%; 75%) |

Every share is within two points of what 32 robots gave. The rule in proportion is 1,242 and 1,389.

## Trained on to 2,000

Passed, at 1,000 more updates in the same task (2,000 since walk C). In brackets the same walk at 1,000.

| Walk | 5 steps late, of 736 | On time | Crawl there at 5 steps, of 512 | Nominal flat, of 736 | `site_crawl2`, of 512 | House falls, of 4,096 |
|---|---|---|---|---|---|---|
| `walk_late_crawl_a2` | 581 (584) | 682 (679) | 448 (404) | 736 (736) | 500 (441) | 913 (840) |
| `walk_late_crawl_b2` | 607 (570) | 651 (689) | 436 (419) | 640 (640) | 492 (485) | 952 (836) |
| `walk_late_crawl_c2` | 623 (569) | 663 (688) | 430 (434) | 640 (640) | 470 (446) | 947 (797) |
| `walk_late_b2` (control: 20 commands in 100 a crawl) | 656 (606) | 648 (674) | 384 (374) | 640 (704) | 443 (384) | 781 (991) |
| walk C | 264 | 693 | 157 | 736 | 493 | 715 |

- **`walk_late_crawl_a2` passes 500 of the website's 512 slow commands, 7 more than walk C**, keeps all 736 on the
  nominal flat floor, and passes 581 at 0.1 s late. Its one weak slow command is forward at 0.02 m/s (23 of 32).
- **Every walk gains slow commands by training on**: 59, 7, 24, and the control 59. So does the control's score
  late: 656, the most of any walk.
- **Three of the four now fail 0.7 and 0.8 mph forward on the model robot**, all 32 tries of each, the control among
  them (at 1,000 it failed backward at 0.7 mph instead). It is not the crawl's share that costs the fast walk.
- **They stand worse.** At 0.1 s late "stand" passes 20, 15, 14 of 32 and the control 4; on time 20, 15, 11 and 5.
  Walk C: 27 on time and 26 at 0.1 s late.
- On time on off-model robots the two that gained most late lost most: 651 and 663 (689 and 688 at 1,000).
- House falls rise in the three late-crawl walks (913 to 952 against 797 to 840) and fall in the control.
- No fall on a flat floor in any test.

## Kept, by the rules of 0125 written before the read

- **Walk C stays the walk.**
- **`walk_late_crawl_b` at 1,000 is kept beside walk C**, as the walk that met 0117's rule: on 96 robots a command it
  passes 1,725 of 2,208 at five steps late (the rule in proportion: 1,242) and 1,456 of 1,536 in `site_crawl2`
  (1,389). It has lost 0.7 and 0.8 mph forward on the model robot, so it is not a walk for the website.
- **The walk named for a bus near 0.1 s stays `walk_late_b` at 1,000.** The rule was 586 or more at five steps late,
  424 or more in `site_crawl2` and 672 or more on the nominal flat floor, on 32 robots. None of the seven meets all
  three: the three at 1,000 pass 584, 570 and 569 late; `a2` passes 581; `b2`, `c2` and the control have 640 on the
  flat floor. `walk_late_crawl_a2` misses by 5 tries of 736 and is ahead of `walk_late_b` in every other column
  (500 against 384 slow commands, 736 against 704 on the flat floor). The rule stands as written; 0127 tests `a2`
  on 96 robots and in the walk-up, with its rule written first.

So there are now two walks beside walk C for a slow bus, neither with everything measured: `walk_late_b` (named;
walk-up 94%) and `walk_late_crawl_b` (kept; walk-up 99%, grab after it 90%, slow commands 95%).

## Predictions of 0125

| Prediction | How sure | Result |
|---|---|---|
| Each of the three late-crawl walks stops within 50 and 25 mm in 90% or more of walk-ups at five steps late. | 55% | **Wrong.** 97.6, 98.8 and 43.5%. |
| At least one reaches 95%. | 35% | **Right.** Two. |
| After the best of those walk-ups the kept late grab picks up 88% or more. | 40% | **Right.** 89.8% after the best walk-up; 90.7% after seed 1's. |
| After every one of the six the grab falls in 5% of tries or more. | 60% | **Right.** 5.6 to 15.2%. |
| On 96 robots `walk_late_crawl_b` still meets 0117's rule in proportion. | 60% | **Right.** 1,725 and 1,456. |
| On 96 robots `walk_late_crawl_a` passes under 1,389 in `site_crawl2`. | 75% | **Right.** 1,352. |
| `walk_late_crawl_a2` and `_b2` both pass 590 or more at five steps late. | 45% | **Wrong.** 581 and 607. |
| All three late-crawl walks pass at least as many of `site_crawl2` at 2,000 as at 1,000. | 30% | **Right.** 500, 492, 470. |
| `walk_late_crawl_b2` still passes none of 32 at 0.8 mph forward on the model robot. | 65% | **Right.** |
| `walk_late_crawl_a2` keeps all 736 on the nominal flat floor. | 50% | **Right.** |
| The control `walk_late_b2` passes under 424 of `site_crawl2`. | 65% | **Wrong.** 443. |
| No walk falls in any flat test. | 80% | **Right.** |

Nine right, three wrong. "What would count as wrong" is not met: two of the three walk-ups are better than
`walk_late_b`'s and the grab after them is better, and no walk loses slow commands between 1,000 and 2,000.

## Not known

- Why seed 3 ends its walk-ups off to the side, and whether its walk at 2,000 still does: 0127.
- Why training on with late readings turns 0.7 mph forward into a sideways drift on the model robot in three walks
  of four, and why these walks stand worse. A real robot is not the model robot; on off-model robots on time the
  same commands pass 18 to 25 of 32.
- How often the recipe gives a walk like `a2`: four more seeds in 0127.
- The walks' own pace and lens height while walking; all walk-ups here take walk C's.
- The robot that grabs is not the robot that walked up.
