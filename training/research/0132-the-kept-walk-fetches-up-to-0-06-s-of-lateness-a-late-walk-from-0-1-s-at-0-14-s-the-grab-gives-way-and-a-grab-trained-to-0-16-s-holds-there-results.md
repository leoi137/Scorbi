# 0132 · The kept walk fetches up to 0.06 s of lateness, a late walk from 0.1 s; at 0.14 s the grab gives way, and a grab trained to 0.16 s holds there; results

19 December 2026, 04:18 UTC. Instance 64350780, session 2026-12-d. Predictions: 0131. Code `4eb4c1e` in
`/workspace/Scorbi_d10`. The wave ran from 02:59 to 04:06 UTC; the GPU was then idle until 04:13 UTC, when 0133's
wave started. 0133 was written and committed at 04:13 UTC, after this wave was read and before this note.

## The table for the build

1,024 off-model robots walk up to an item by the simulated detector (lens taken as 93.5 mm, pace 1.23), every robot
reading its joints late by the steps given (0.02 s each). "Reaches" is the share that stop with the item within 50 mm
ahead and 25 mm to the side of where they believe it is. Then `grab_site_blind_reach_late_d` starts from where each
stopped, with the same lateness: picked up / held to the end / fell, in %. On time and five steps are from 0124,
0128 and 0130.

| Readings late by | walk C | `walk_late_crawl_a2` | `walk_late_crawl_f` at 2,000 | Named by 0131's rule |
|---|---|---|---|---|
| 0 | 82.8%; 89.2 / 85.9 / 2.9 | 94.0%; 90.9 / 87.3 / 3.1 | 81.5%; 80.8 / 78.3 / 8.3 | walk C (`a2` leads by 1.7) |
| 2 steps, 0.04 s | 81.3%; 92.0 / 87.3 / 3.5 | 97.8%; 91.7 / 88.2 / 5.4 | 95.1%; 89.8 / 85.8 / 5.6 | walk C |
| 3 steps, 0.06 s | 77.5%; 92.0 / 88.0 / 3.0 | 98.5%; 92.2 / 88.3 / 4.2 | 95.5%; 89.8 / 85.5 / 6.8 | walk C (`a2` leads by 0.2) |
| 5 steps, 0.1 s | 48.4%; 83.8 / 77.9 / 7.1 | 98.9%; 89.3 / 83.4 / 5.6 | 97.7%; 89.5 / 83.2 / 6.6 | `a2` (`f` leads by 0.2) |
| 7 steps, 0.14 s | 50.7%; 74.9 / 65.8 / 14.4 | 96.2%; 83.0 / 73.3 / 8.6 | 97.8%; 84.1 / 75.5 / 9.7 | `a2` (`f` leads by 1.1) |

The same walks in the tolerance test (23 commands by 32 off-model robots, of 736), which is what a remote steers by:

| Readings late by | walk C | `a2` | `f` at 2,000 | `walk_late_crawl_a3` (control) | `walk_late8_crawl_a3` |
|---|---|---|---|---|---|
| 0 | 693 | 682 | 656 | 652 | 627 |
| 1 | 642 | | | | |
| 2 | 539 | 677 | 660 | 686 | 655 |
| 3 | 384 | 666 | 656 | | |
| 5 | 264 | 581 | 613 | 604 | 646 |
| 7 | 473 | 456 | 451 | 455 | 565 |

- **Walk C fetches as well at 0.04 and 0.06 s as on time**: the grab after it picks up 92% and holds 87 to 88%. It
  stops 26 and 33 mm short there, with only 43 and 25% of items in the grab's start box, and the grab does not mind.
  At 0.1 s it breaks: 48% of walk-ups, 84% picked up, 7% falls.
- **It can no longer be steered well from 0.04 s**: 539 of 736 commands at two steps and 384 at three, where `a2`
  passes 677 and 666. The walk-up needs less of a walk than a remote does.
- **`a2` is within two points of the best at every lateness and the best or level from 0.04 s on.** `f` is level
  with it from 0.1 s and 10 points behind it on time. Every walk-up stops and none falls.
- **At 0.14 s the walk-up holds and the grab does not.** `a2` and `f` still reach 96 and 98%; the grab after them
  picks up 83 and 84% and holds 73 and 76%, and falls in 9 to 10%.
- **Walk C passes more commands at seven steps than at three or five** (473; 384; 264). It is not one number
  drifting: forward, the turns and the fast commands come back (forward at top speed 32 of 32, the fast curve 25,
  where five steps had 17 and 5), and backward and sideways to the right go (7 and 0). Checked that the test ran at
  seven steps. Not known why; its walk-up at seven is no better than at five.

## The grab alone, on the boxes

Off-model robots, 1,024 tries: picked up / held to the end (fell), in %.

| Grab | On time | 3 steps | 5 steps | 7 steps | Tolerance reach test |
|---|---|---|---|---|---|
| `grab_site_blind_reach_late_d` (kept) | 93 / 89 | 95.1 / 91.1 (2.3) | 95 / 90 | 87.6 / 77.9 (8.6) | 94 / 90 |
| `late_d2` (it, 1,000 more, seed 1) | 95.9 / 93.4 | | 93.0 / 87.6 (5.9) | 86.4 / 77.9 (13.3) | 95.0 / 92.5 |
| `late_d3` (seed 2) | 93.5 / 89.0 | | 92.4 / 85.5 (4.9) | 87.5 / 77.9 (11.2) | 94.7 / 90.0 |
| `grab_site_blind_reach_late8_d` (0 to 8 steps late, seed 1) | 90.8 / 87.2 (2.5) | | 96.8 / 89.6 (1.1) | 93.8 / 86.6 (3.6) | 91.0 / 87.6 (2.4) |

- **Trained to five steps, the grab holds 78% at seven** (90% at five). All three such grabs hold 798 of 1,024; their
  other counts differ (held for 2 s: 80, 77 and 81%), so I take the equal number as chance. Not looked into further.
- **Trained to eight, it holds 87% at seven and falls in 4%**, holds as much at five (90%, 1% falls), and gives up
  2 to 3 points on time and in the tolerance reach test.

## The walk trained to 0.16 s

`walk_late8_crawl_a3` (from `a2`, 1,000 updates with readings 0 to 8 steps late) against its control
`walk_late_crawl_a3` (the same with 0 to 5):

- At seven steps late it passes 565 of 736, 110 over the control and 109 over `a2`; at five 646 (604); on time 627
  (652). The slow commands in that world at five steps: 497 of 512 (428).
- On the model robot it passes all 672 moving tries of the nominal flat floor and fails both stand commands, 64
  tries, on the height line of 0130: it carries the body at 60.5 mm, 0.4 mm under 60.9. It ends no more than 13 mm
  from where it stood. `site_crawl2` 448 of 512 (the control 432, `a2` 500): backward and left at 0.02 m/s pass
  none. House falls 989 of 4,096.
- Its walk-up reaches 95.3% at five steps and 97.8% at seven; the kept late grab after it picks up 88.3% and 79.9%.

## Kept and named, by the rules of 0131 written before the read

- **Nothing kept or named for a bus up to 0.1 s changes**: walk C; `walk_late_crawl_b` at 1,000 beside it;
  `walk_late_crawl_f` at 2,000 named for a slow bus; `grab_site_blind_reach_late_d`.
- **The table names walk C up to 0.06 s and `a2` at 0.1 and 0.14 s**, for the fetch. The name of 0130 is `f`'s and
  the table's walk at 0.1 s is `a2`: they are 0.2 points apart there and the table's rule prefers the walk listed
  first. `a2` is the one I would put on a robot whose bus time is not yet measured: it is within two points of the
  best fetch at every lateness and can be steered at all of them.
- **`walk_late8_crawl_a3` is not named**: 109 over `a2` at seven steps (the rule: 40) and a walk-up of 97.8% (90%),
  but the grab after it picks up 79.9% (85%). That grab is the one trained to five steps; 0133 puts the Late8 grab
  after it.
- **`grab_site_blind_reach_late8_d` is named for a bus near 0.15 s, one run, not repeated**: at seven steps it holds
  86.6%, 8.7 points over the kept late grab (the rule: 5), and in the tolerance reach test 87.6%, 2.4 under it (3).

## Predictions of 0131

| Prediction | How sure | Result |
|---|---|---|
| Walk C reaches 70% or more at two steps late. | 55% | **Right.** 81.3%. |
| Walk C reaches under 70% at three steps late. | 55% | **Wrong.** 77.5%. |
| `a2` reaches 94% or more at two and at three steps late. | 65% | **Right.** 97.8 and 98.5%. |
| `f` reaches under 94% at two steps late. | 55% | **Wrong.** 95.1%. |
| `f` reaches 94% or more at three steps late. | 50% | **Right.** 95.5%. |
| At seven steps late `a2` reaches 85% or more. | 45% | **Right.** 96.2%. |
| At seven steps late `f` reaches 85% or more. | 45% | **Right.** 97.8%. |
| At seven steps late walk C reaches under 35%. | 65% | **Wrong.** 50.7%. |
| `a2` passes 450 or more of 736 at seven steps late. | 50% | **Right.** 456. |
| The kept late grab holds 80% or more of the boxes at seven steps late. | 50% | **Wrong.** 77.9%. |
| It falls in 8% of tries or more at seven steps late. | 55% | **Right.** 8.6%. |
| After `a2`'s walk-up at seven steps late the grab picks up 80% or more. | 40% | **Right.** 83.0%. |
| `walk_late8_crawl_a3` passes 40 or more over its control at seven steps late. | 55% | **Right.** 110 over. |
| It passes at least as many of `site_crawl2` as the control (432). | 45% | **Right.** 448. |
| It keeps all 736 on the nominal flat floor. | 45% | **Wrong.** 672: every moving try passes, the 64 stand tries fail the height line by 0.4 mm. |
| `grab_site_blind_reach_late8_d` holds 85% or more of the boxes at seven steps late. | 50% | **Right.** 86.6%. |
| It holds within 3 points of the mean of its two controls in the tolerance reach test (91.25%). | 55% | **Wrong.** 3.65 under: 87.6%. |
| No walk falls in any flat test. | 80% | **Right.** |

Twelve right, six wrong. "What would count as wrong" is not met either way: at seven steps the grab after `a2`'s
walk-up is 6 points under five steps and the kept grab alone holds 12 points less, so 0.14 s was not covered; and
both new runs are better at seven steps than what they started from.

## What this changes for the build

- Read the board's time for all 15 servos against the first table. Up to about 0.06 s the kept walk fetches; for a
  remote, `a2` already steers better from 0.04 s. From about 0.1 s it is `a2` (or `f`). Near 0.15 s it is `a2` or
  `f` with the Late8 grab, which 0133 tests together.
- `a2`, `f` and `walk_late_crawl_b` are exported to ONNX (`runs/dev/2026-12-19_session_d_d10/export` on Drive),
  beside the eight exported on 18 December (`runs/dev/2026-12-18_session_d_d7/export`); each matches its network
  on the orb to 7e-6 or better.
- A fetch on time with walk C and the kept late grab: 89% picked up, 86% held. The same with `a2`: 91% and 87%.

## Not known

- The Late8 grab after a walk-up, and whether its gain repeats: 0133.
- Why walk C follows more commands at 0.14 s than at 0.06 or 0.1 s.
- Lateness between the steps tested, and lateness that changes from one reading to the next: every robot here is
  late by one fixed number of steps for a whole try.
- The robot that grabs is not the robot that walked up; each walk's own pace and lens height are not fitted.
