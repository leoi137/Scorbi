# 0124 · With readings 0.1 s late the kept walk reaches half the items and a late walk nine in ten; half the commands a crawl wins back the slow ones in one seed of three; results

18 December 2026, 19:12 UTC. Instance 64350780, session 2026-12-d. Predictions: 0122. Code `92fa682` in
`/workspace/Scorbi_d6`. The wave ran from 16:26 to 18:01 UTC; the GPU was then idle until 19:08 UTC. Lane A's smoke
failed twice before it passed at 16:28 UTC: the copy of the code had no `scorpion/` and no `training/build/`.

0125 (the next wave's predictions) was written and committed at 19:08 UTC, after this wave was read at 19:05 and
before this note. Its header says 19:14 UTC: that time is wrong, and the note is left as it is.

## The walk-up and the grab after it

1,024 off-model robots walk up to a point by the simulated detector of 0110, lens taken as 93.5 mm up. "Within" is
the share that stop with the item truly within 50 mm ahead and 25 mm to the side of where they believe it is. The
grab is `grab_site_blind_reach_late_d` at 1,000 in its `-Late` task with the same lateness, started from where each
walk-up stopped, on robots drawn again: picked up / held to the end / fell, in %.

| Walk | Readings | Pace taken | Within 50 and 25 mm | Within 30 and 15 | Off ahead: mean, sd | Side, 95% under | Seconds to stop, median | Grab after |
|---|---|---|---|---|---|---|---|---|
| walk C | on time (0111's stop) | 1.23 | 83% | 46% | -15, 16 mm | 35 mm | 5.5 | 89 / 86 / 3 |
| walk C | 0.1 s late | 1.23 | 48% | 10% | -18, 39 mm | 78 mm | 6.2 | 84 / 78 / 7 |
| `walk_late_b` | on time | 1.23 | 89% | 61% | +2, 16 mm | 31 mm | 5.0 | 86 / 83 / 8 |
| `walk_late_b` | 0.1 s late | 1.23 | 94% | 69% | -12, 11 mm | 26 mm | 5.4 | 88 / 82 / 7 |
| `walk_late_b` | 0.1 s late | 1.0 | 92% | 63% | +10, 13 mm | 29 mm | 5.9 | 82 / 75 / 11 |

- **Every robot stops and none falls in any walk-up**, whatever the walk and the lateness.
- **With readings 0.1 s late walk C leaves the item where the robot believes it in 48% of walk-ups** (on time 83%),
  and in the grab's start box in 21% (68%). The spread ahead goes from 16 to 39 mm.
- **`walk_late_b` is better late than walk C is on time**: 94%, spread 11 mm. On time it is 89%.
- **The grab loses less than the walk-up does.** After walk C late it still picks up 84% (89% on time): it was
  trained with the place off by up to 50, 40 and 20 mm. After `walk_late_b` late it picks up 88% and holds 82%.
- **The grab falls more after a late walk-up or a late walk**: 7 to 11% against 3%. Not looked into.
- **The pace of 1.23 is walk C's.** Taking 1.0 for `walk_late_b` moves the mean from 12 mm short to 10 mm past and
  puts more items in the grab's start box (97% against 88%), yet the grab after it is worse (82% picked up, 11%
  falls). Its own pace is somewhere between; not fitted.

## The late walk with half its commands a crawl

Passed, at 1,000 updates. The tolerance test is of 736 on off-model robots; "crawl there" is the 16 slow commands in
the same world, of 512; the last four columns are the model robot on time.

| Walk | On time | 2 steps | 5 steps (0.1 s) | Crawl there: on time / 2 / 5 | Nominal flat, of 736 | `site_crawl2`, of 512 | Stop, of 384 | House falls, of 4,096 |
|---|---|---|---|---|---|---|---|---|
| walk C (kept) | 693 | 539 | 264 | 440 / 353 / 157 | 736 | 493 | 384 | 715 |
| `walk_late_a` (0117, seed 1) | 657 | 644 | 584 | 426 / 437 / 368 | 672 | 408 | | 860 |
| `walk_late_b` (0117, seed 2) | 674 | 690 | 606 | 409 / 426 / 374 | 704 | 384 | | 991 |
| `walk_late_crawl_a` (seed 1) | 679 | 660 | 584 | 451 / 449 / 404 | 736 | 441 | 384 | 840 |
| `walk_late_crawl_b` (seed 2) | 689 | 703 | 570 | 465 / 462 / 419 | 640 | 485 | 384 | 836 |
| `walk_late_crawl_c` (seed 3) | 688 | 693 | 569 | 442 / 473 / 434 | 640 | 446 | 382 | 797 |

- **More crawl commands win back slow commands in every seed**: 441, 485 and 446 of `site_crawl2` against 408 and
  384, and 404 to 434 of the slow commands at 0.1 s late against 368 and 374. Seed 2 is 8 short of walk C's 493.
- **It costs little at 0.1 s late**: 584, 570 and 569 against 584 and 606. What fails there is what failed before:
  0.7 and 0.8 mph forward (4 to 21 of 32), the fast curve and the fast diagonal (1 to 4); and in seeds 1 and 2
  sideways at 0.5 mph (19 to 25).
- **Seeds 2 and 3 fail 0.7 and 0.8 mph forward on the model robot, all 32 tries of each.** They go at the speed
  asked (0.30 to 0.35 m/s) and drift sideways at 0.05 to 0.07 m/s: "off course". Seed 1 keeps all 736. So the seed
  with the best crawl has lost the fast walk straight ahead on the robot it was not trained on.
- What each still loses of `site_crawl2`: sideways at 0.02 m/s (seed 1 right 0 of 32 and left 18, seed 2 right 12,
  seed 3 left 0), seed 1 backward at 0.02 m/s (15; walk C 17), and seed 3 the slide along a door frame to the
  left (0).
- No fall on a flat floor. House falls 797 to 840 of 4,096 (walk C 715, the late walks 860 and 991).

## The trained-on grab again

`grab_site_blind_reach_late_d3` (the kept late grab, 1,000 more in its own task, seed 2), picked up / held:
boxes on time 94 / 89, 0.1 s late 92 / 85.5, tol 95 / 90; round items 81 / 77, 0.1 s late 76 / 68. The control of 0119
(`late_d2`, seed 1) had 96 / 93, 93 / 88, 95 / 92. **The control's gain does not repeat**: seed 2 is where the kept
grab is (93 / 89, 95 / 90, 94 / 90), and 4.5 points under it held at 0.1 s late.

## Kept, by the rules of 0122 written before the read

- **Walk C stays the walk.**
- **A late-crawl walk beside it:** 0117's rule is 414 or more at five steps late and 463 or more in `site_crawl2`.
  `walk_late_crawl_b` meets it (570 and 485); `_a` (441) and `_c` (446) do not. One seed of three: the recipe does
  not count as found. By 0122's wording `walk_late_crawl_b` would be kept beside walk C. 0125, written after this
  read, makes that wait for the same test on 96 robots a command, because the run was picked on its own test, and
  because it has lost 0.7 and 0.8 mph forward on the model robot, which 0117's rule does not look at.
- **The walk named for a bus near 0.1 s stays `walk_late_b` at 1,000**: no late-crawl walk passes 586 at five steps
  late (584, 570, 569).
- **The kept blind grab stays `grab_site_blind_reach_late_d`**: `late_d2` and `late_d3` do not both hold 91% in tol
  and 88% at five steps late (92.5 and 87.6; 90.0 and 85.5).

## Predictions of 0122

| Prediction | How sure | Result |
|---|---|---|
| `walk_late_crawl_a` and `_b` each pass more of `site_crawl2` than the late walk of their seed. | 60% | **Right.** 441 over 408, 485 over 384. |
| At least one of the three passes 463 or more of `site_crawl2`. | 30% | **Right.** Seed 2: 485. |
| All three pass 550 or more at five steps late. | 60% | **Right.** 584, 570, 569. |
| None falls in any flat test. | 80% | **Right.** |
| Walk C's walk-up at five steps late: every robot stops, under 60% within 50 and 25 mm. | 60% | **Right.** All stop; 48%. |
| `walk_late_b`'s walk-up at five steps late: 70% or more within 50 and 25 mm. | 50% | **Right.** 94% and 92%. |
| `walk_late_b`'s walk-up on time is within 5 points of walk C's 83%. | 50% | **Wrong.** 6 over: 89%. Only the pace of 1.23 was run on time. |
| The best walk-up at five steps late, then the kept grab: 80% or more picked up. | 45% | **Right.** 88.0%. |
| `late_d3` holds 92% or more of the boxes in tol. | 35% | **Wrong.** 90.0%. |
| It holds 88% or more at five steps late. | 45% | **Wrong.** 85.5%. |

Seven right, three wrong. "What would count as wrong" is not met: all three walks pass more of `site_crawl2` than
408, and walk C's walk-up late is far from as good as on time.

## What this changes for the build

- If the board reads all 15 servos in about 0.1 s, fetching needs a late walk: walk C would put the robot where it
  believes the item is in one walk-up of two. With `walk_late_b` and the kept late grab, simulated, 88% of items are
  picked up after the walk-up and 82% held.
- A fast bus still gives the best robot: walk C on time and the grab after it, 89% and 86%, with fewer falls.
- The walk-up's two fitted numbers (lens height while walking, metres walked for each asked) are per walk as well
  as per build.

## Not known

- Whether seed 2's crawl holds on other test robots, whether training on brings the other seeds to it, and how the
  late-crawl walks do in the walk-up: 0125.
- Why two of three seeds drift sideways at 0.7 mph on the model robot when half the commands are a crawl.
- Why the grab falls two to three times as often after a late walk-up or a late walk.
- The robot that grabs is not the robot that walked up: each test draws its own off-model robots.
