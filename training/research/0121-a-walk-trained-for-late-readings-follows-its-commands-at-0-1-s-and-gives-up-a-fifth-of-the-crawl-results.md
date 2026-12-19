# 0121 · A walk trained for late readings follows its commands at 0.1 s, and gives up a fifth of the crawl; results

18 December 2026, 14:37 UTC. Instance 64350780, session 2026-12-d. Predictions: 0117. Code `be0841d` in
`/workspace/Scorbi_d2`. The wave ran from 12:38 to 14:05 UTC.

The tolerance test is 23 commands by 32 off-model robots, every robot reading its joints late by the number of
control steps given (0.02 s each). "Crawl there" is the 16 slow commands of `--crawl` in the same world, of 512.
`site_crawl2`, the nominal flat floor and the house are the model robot on time, as in 0108. No try of any walk
in any of these tests fell on a flat floor.

| Walk | On time, of 736 | 2 steps | 5 steps (0.1 s) | Crawl there: on time / 2 / 5, of 512 | Nominal flat, of 736 | `site_crawl2`, of 512 | House falls |
|---|---|---|---|---|---|---|---|
| walk C (kept) | 693 | 539 | 264 | 440 / 353 / 157 | 736 | 493 | 715 |
| `walk_c_on_a` (0107: its own task, 1,000 more) | 689 | 556 | 218 | | 736 | 446 | 735 |
| `walk_real_a` (0107: off-model robots, readings 0 or 1 step late) | 696 | 659 | 329 | | 676 | 475 | 936 |
| `walk_late_a` (readings 0 to 5 steps late, seed 1) | 657 | 644 | 584 | 426 / 437 / 368 | 672 | 408 | 860 |
| `walk_late_b` (seed 2) | 674 | 690 | 606 | 409 / 426 / 374 | 704 | 384 | 991 |

- **Trained with readings 0 to 5 steps late, the walk passes 584 and 606 of 736 at five steps, where walk C passes
  264.** Every slow and middling command passes 26 or more of 32 in both seeds at five steps (walk C: backward at
  0.7 mph and sideways at 0.5 mph pass none). What stays short is 0.7 to 0.8 mph forward (12 to 23 of 32), the fast
  curve and the fast diagonal (3 to 13), and standing still (12 and 18 of 32; walk C on time 27).
- **It pays on the model robot.** `site_crawl2`, the website's slow commands: 408 and 384 of 512 against walk C's
  493; the control that only trained on has 446. On the nominal flat floor 672 and 704 of 736 against 736. Its house
  falls are 860 and 991 against 715.
- **On off-model robots on time it pays little**: 657 and 674 against 693, and 426 and 409 of the crawl commands
  against 440.
- **Walk C's crawl is what a slow bus takes first.** Of its 512 slow tries on off-model robots it passes 440 on
  time, 353 at two steps and 157 at five. The walk-up to an item (0110) is steered by these commands, and its
  simulated robots read 0 or 1 step late.
- **One step of lateness in training is worth two in the test.** `walk_real_a` passes 659 at two steps (walk C 539)
  and loses 18 of the 493 slow commands on the model robot. At five steps it is where walk C is (329). One run.
- Training on does not teach it: the control has 218 at five steps.

**Kept: walk C, unchanged**, by the rule of 0117 written before the read: both late walks pass more than 150 over
walk C at five steps (320 and 342), and both lose more than 30 of its 493 in `site_crawl2` (85 and 109). For a robot
whose bus is measured at about 0.1 s, `walk_late_b` at 1,000 is the walk there is, with a crawl a fifth worse.
0119 looks at the earlier checkpoints of both.

| Prediction of 0117 | How sure | Result |
|---|---|---|
| `walk_real_a` passes under 350 at five steps late. | 60% | **Right.** 329. |
| `walk_c_on_a` passes within 40 of walk C at five steps late. | 65% | **Wrong.** 46 under: 218. |
| `walk_late_a` passes 550 or more at five steps late. | 50% | **Right.** 584. |
| `walk_late_a` falls in no try at 0, 2 or 5 steps late. | 75% | **Right.** |
| `walk_late_a` passes under 700 of 736 on the nominal flat floor. | 60% | **Right.** 672. |
| `walk_late_a` passes 460 or more of 512 in `site_crawl2`. | 50% | **Wrong.** 408. |
| The two seeds differ by 30 tries or more at five steps late. | 50% | **Wrong.** 22. |
| Walk C passes 80% or more of the crawl commands at five steps late. | 50% | **Wrong.** 31%: 157 of 512. |

Four right, four wrong. "What would count as wrong" is not met: both seeds pass well over 400.

## What this changes for the build

- Under about 0.04 s of bus time, walk C is the walk and loses a quarter of its fast commands; `walk_real_a` is the
  one to try beside it.
- At about 0.1 s walk C cannot be steered to an item, and a late walk can. The time to read all 15 servos on the
  board is still the number that chooses.

## Not known

- The walk-up of 0110 with a late walk, and with readings more than one step late: not run.
- Why the late walks stand worse (12 and 18 of 32 at five steps). A robot standing still gets the same old reading
  whatever the lateness; the test's "stand" may be failing on a slow drift. Not looked at.
- Lateness on the way out, from the policy to the servos, beyond the 0 to 2 steps the walk trains with.
