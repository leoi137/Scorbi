# 0134 · The grab trained to 0.16 s repeats on a second seed, which takes the name; after a late walk at 0.14 s it picks up 88%, and on time it costs eight points; results

19 December 2026, 05:07 UTC. Instance 64350780, session 2026-12-d. Predictions: 0133. Code `4eb4c1e` in
`/workspace/Scorbi_d10`, unchanged. The wave ran from 04:13 UTC; lane A finished at 04:35 UTC and lane B at 04:54
UTC. No test exited with an error and `q_d11.failed` does not exist. The GPU has been idle since 04:54 UTC.

Everything here is simulation on off-model robots (the guessed ranges listed in `training/SESSION-2026-12-c.md`). The robot has not been built and its
board's time to read 15 servos has not been measured.

## The table for the build, with the grab trained to 0.16 s

1,024 off-model robots, starting where each walk-up stopped (the stops of 0111, 0122, 0127, 0129, 0131 and this
wave), every robot reading its joints late by the steps given (0.02 s each), in the grab as in the walk-up. Picked up
/ held to the end / fell, in %. "Kept" is `grab_site_blind_reach_late_d` (0132's numbers); "Late8" is
`grab_site_blind_reach_late8_d`, seed 1.

| Readings late by | walk C: kept | walk C: Late8 | `a2`: kept | `a2`: Late8 | `f` at 2,000: kept | `f`: Late8 | Late8 walk: kept | Late8 walk: Late8 |
|---|---|---|---|---|---|---|---|---|
| 0 | 89.2 / 85.9 / 2.9 | 81.2 / 78.7 / 4.7 | 90.9 / 87.3 / 3.1 | 83.3 / 79.7 / 6.6 | 80.8 / 78.3 / 8.3 | 65.1 / 62.7 / 15.0 | 83.4 / 80.2 / 4.3 | 77.7 / 75.0 / 6.5 |
| 2 steps, 0.04 s | 92.0 / 87.3 / 3.5 | 86.7 / 83.5 / 3.9 | 91.7 / 88.2 / 5.4 | 89.5 / 85.1 / 4.6 | 89.8 / 85.8 / 5.6 | 82.9 / 80.3 / 7.8 | | |
| 3 steps, 0.06 s | 92.0 / 88.0 / 3.0 | 88.2 / 84.8 / 3.7 | 92.2 / 88.3 / 4.2 | 91.4 / 87.2 / 4.9 | 89.8 / 85.5 / 6.8 | 86.6 / 82.2 / 6.2 | 91.1 / 86.3 / 4.7 | 84.9 / 81.6 / 7.5 |
| 5 steps, 0.1 s | 83.8 / 77.9 / 7.1 | 75.7 / 71.8 / 10.1 | 89.3 / 83.4 / 5.6 | 91.1 / 85.2 / 5.6 | 89.5 / 83.2 / 6.6 | 88.6 / 82.7 / 6.6 | 88.3 / 82.3 / 6.5 | 87.2 / 83.0 / 6.9 |
| 7 steps, 0.14 s | 74.9 / 65.8 / 14.4 | 75.4 / 69.3 / 14.3 | 83.0 / 73.3 / 8.6 | 88.1 / 81.0 / 7.8 | 84.1 / 75.5 / 9.7 | 88.8 / 80.0 / 8.3 | 79.9 / 70.8 / 9.0 | 88.7 / 81.8 / 7.3 |

The pair named for each lateness, by 0133's rule (most picked up; a lead of under two points goes to the walk
earlier in the list and to the kept late grab):

| Readings late by | Pair named | Picks up | What led, and by how much |
|---|---|---|---|
| 0 | walk C, kept late grab | 89.2% | `a2` with the kept grab, by 1.7 |
| 0.04 s | walk C, kept late grab | 92.0% | nothing |
| 0.06 s | walk C, kept late grab | 92.0% | `a2` with the kept grab, by 0.2 |
| 0.1 s | `a2`, kept late grab | 89.3% | `a2` with the Late8 grab, by 1.8; `f` with the kept grab, by 0.2 |
| 0.14 s | `a2`, Late8 grab | 88.1% | `f` with the Late8 grab, by 0.7; the Late8 walk with it, by 0.6 |

- **The Late8 grab moves the fetch at 0.14 s from 83 to 88% picked up and from 73 to 81% held** after `a2`'s
  walk-up, and by about as much after `f`'s (84.1 to 88.8; 75.5 to 80.0). What it gained alone on the boxes (0132)
  reaches the fetch.
- **Not after walk C.** At seven steps the Late8 grab picks up 75.4% after walk C's walk-up against the kept grab's
  74.9%, half a point, and falls as often (14.3 and 14.4%). Walk C's walk-up reaches the item in 50.7% there (0132).
- **On time the Late8 grab costs 6 to 16 points picked up**: 81.2 against 89.2 after walk C, 83.3 against 90.9 after
  `a2`, 65.1 against 80.8 after `f`. At 0.04 and 0.06 s it is still under the kept grab after every walk. It is a
  grab for a slow bus only.
- `a2` stays within two points of the best pair at every lateness, with the kept grab up to 0.1 s and the Late8 grab
  at 0.14 s. That is what 0132 said of it with the kept grab alone, less the 0.14 s row, where it was 1.1 behind.

## The second seed

`grab_site_blind_reach_late8_d_b` (run `2026-12-19_04-13-33_grab_site_blind_reach_late8_d_b`, 1,000 updates from
`grab_site_blind_reach_late_d` at 1,000, seed 2). On the boxes, 1,024 off-model robots: picked up / held / fell, in %.

| Readings late by | Kept late grab | Late8, seed 1 | Late8, seed 2 |
|---|---|---|---|
| 0 | 93 / 89 | 90.8 / 87.2 / 2.5 | 94.0 / 90.8 / 1.7 |
| 5 steps | 95 / 90 | 96.8 / 89.6 / 1.1 | 95.0 / 88.4 / 1.9 |
| 7 steps | 87.6 / 77.9 / 8.6 | 93.8 / 86.6 / 3.6 | 94.6 / 87.0 / 3.1 |
| Tolerance reach test | 94 / 90 | 91.0 / 87.6 / 2.4 | 95.6 / 91.5 / 1.6 |

After `a2`'s walk-ups:

| Readings late by | Kept late grab | Late8, seed 1 | Late8, seed 2 |
|---|---|---|---|
| 5 steps, 0.1 s | 89.3 / 83.4 / 5.6 | 91.1 / 85.2 / 5.6 | 93.1 / 89.4 / 4.2 |
| 7 steps, 0.14 s | 83.0 / 73.3 / 8.6 | 88.1 / 81.0 / 7.8 | 87.5 / 82.2 / 9.0 |

- Both seeds hold 87% of the boxes at seven steps late where the kept grab holds 78%. Seed 2 does not lose the three
  points on time and in the tolerance reach test that seed 1 lost.
- After `a2`'s walk-up at 0.1 s seed 2 picks up 93.1%, 3.8 over the kept grab, and holds 89.4%, six over it. That
  is one test of 1,024 robots and seed 2 was tried after no other walk-up. 0133's rule for the table names its pair
  from the column measured after every walk, which is seed 1's, so the 0.1 s row above stays `a2` with the kept grab.
  Whether seed 2 should take that row is not decided by this wave; 0135 tests it after every walk-up, with its rule
  written first.

## The Late8 walk

`walk_late8_crawl_a3` at 1,000, walk-ups of 1,024 off-model robots:

| Readings late by | Within 50 and 25 mm | Within 30 and 15 mm | Item in the grab's start box | Off ahead, mean and sd | Fell |
|---|---|---|---|---|---|
| 0 | 70.3% | 42.2% | 68% | -14 mm, 18 mm | 0.0% |
| 3 steps | 90.7% | 63.4% | 80% | -13 mm, 12 mm | 0.0% |
| 7 steps (0132) | 97.8% | | | | |

On time it reaches 70.3%, under walk C's 82.8% and `a2`'s 94.0%. It stops 14 mm short on average, with a spread on
time of 18 mm. I have not looked at why and do not say.

## Kept and named, by the rules of 0133 written before the read

- **Nothing kept or named for a bus up to 0.1 s changes.** Walk C is the walk; `walk_late_crawl_b` at 1,000 beside
  it; the slow-bus walk name stays `walk_late_crawl_f` at 2,000; the blind grab is `grab_site_blind_reach_late_d`.
- **The grab for a bus near 0.15 s is repeated, and its name goes to seed 2,
  `grab_site_blind_reach_late8_d_b` at 1,000.** The rule asked seed 2 for 82.9% held at seven steps late and 87.0% in
  the tolerance reach test: it holds 87.0% and 91.5%. Seed 1 holds 86.6% at seven steps, not more than seed 2, so by
  the rule the name moves. The lead at seven steps is 0.4 of a point, four robots of 1,024; what separates the seeds
  is the on-time and tolerance numbers, which the rule did not ask about.
- **`walk_late8_crawl_a3` is not named.** The rule asked that the Late8 grab after its walk-up at seven steps pick
  up 85% or more (88.7%: met) and at least as much as after `a2`'s and after `f`'s (88.1% and 88.8%: not met, by 0.1
  of a point, one robot of 1,024). I apply the rule as written. Its on-time walk-up at 70.3% is the better reason not
  to build on it.

## Predictions of 0133

| Prediction | How sure | Result |
|---|---|---|
| After `a2`'s walk-up at seven steps the Late8 grab picks up 88% or more. | 55% | **Right**: 88.1% (kept 83.0%). |
| After `f`'s at seven steps: 88% or more. | 50% | **Right**: 88.8% (84.1%). |
| After `walk_late8_crawl_a3`'s at seven steps: 88% or more. | 45% | **Right**: 88.7% (79.9%). |
| After each of walk C's, `a2`'s and `f`'s walk-ups at seven steps it falls less often than the kept late grab did. | 65% | **Right**: 14.3, 7.8, 8.3% against 14.4, 8.6, 9.7%. After walk C the difference is one robot. |
| After `a2`'s walk-up at five steps it picks up 87.3% or more. | 65% | **Right**: 91.1%. |
| After walk C's walk-up on time it picks up under 89.2%. | 60% | **Right**: 81.2%. |
| After walk C's walk-ups at two and at three steps it picks up 90% or more. | 50% | **Wrong**: 86.7% and 88.2%. |
| `walk_late8_crawl_a3`'s walk-up on time reaches 90% or more within 50 and 25 mm. | 50% | **Wrong**: 70.3%. |
| Seed 2 holds 85% or more of the boxes at seven steps late. | 55% | **Right**: 87.0%. |
| Seed 2 holds 88% or more in the tolerance reach test. | 40% | **Right**: 91.5%. |
| Seed 2 holds 87% or more on time. | 50% | **Right**: 90.8%. |

Nine of eleven. **What would have counted as wrong** did not happen after the late walks (5.1, 4.7 and 8.8 points
over the kept grab at seven steps) and did happen after walk C (0.5 of a point). Both wrong predictions overrated
what was trained for a slow bus when the bus is fast: the Late8 grab after walk C at 0.04 and 0.06 s, and the Late8
walk on time.

## What this changes for the build

- Up to 0.06 s of lateness: nothing. Walk C with the kept late grab; `a2` is within two points and is the one that
  can still be steered (0132).
- At 0.1 s: `a2` with the kept late grab. The Late8 grab's second seed may be better there (93.1% after `a2`); 0135.
- Near 0.15 s: `a2` with the Late8 grab picks up 88%. A fetch there loses about four points on a fast bus's 92%,
  where with the kept grab it lost nine.
- A Late8 grab on a fast bus is a mistake of 6 to 16 points. The grab has to be chosen after the bus is measured.

## Not known

- The board's time to read 15 servos. Every row above is one guess at it.
- Seed 2 after walk-ups other than `a2`'s at 0.1 and 0.14 s (0135).
- Why the Late8 walk stops short on time.
- Whether a third seed of the Late8 grab would repeat seed 2's on-time numbers or seed 1's.
- Anything on the real robot.
