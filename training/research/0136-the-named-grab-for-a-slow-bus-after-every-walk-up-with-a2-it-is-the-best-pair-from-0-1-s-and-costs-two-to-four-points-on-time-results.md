# 0136 · The named grab for a slow bus after every walk-up: with `a2` it is the best pair from 0.1 s, and it costs two to four points on time; results

19 December 2026, 05:18 UTC. Instance 64350780, session 2026-12-d. Predictions: 0135. Code `4eb4c1e` in
`/workspace/Scorbi_d10`, unchanged. Tests only, no training: 17 tests from 05:09 to 05:17 UTC, all exited 0,
`q_d12.failed` does not exist. Both seeds of the Late8 grab were then exported to ONNX.

Everything here is simulation on off-model robots (the guessed ranges listed in `training/SESSION-2026-12-c.md`).
The robot has not been built and its board's time to read 15 servos has not been measured.

## The table for the build

1,024 off-model robots, starting where each walk-up stopped (the same stop files as 0132 and 0134), reading their
joints late by the steps given (0.02 s each) in the walk-up and in the grab. Picked up / held to the end / fell, in
%. "Kept" is `grab_site_blind_reach_late_d`; "Late8" is `grab_site_blind_reach_late8_d_b` at 1,000, seed 2, the grab
named for a bus near 0.15 s. Seed 1's numbers are in 0134. `a2` at 0.1 and 0.14 s is from 0134.

| Readings late by | walk C: kept | walk C: Late8 | `a2`: kept | `a2`: Late8 | `f` at 2,000: kept | `f`: Late8 | Late8 walk: kept | Late8 walk: Late8 |
|---|---|---|---|---|---|---|---|---|
| 0 | 89.2 / 85.9 / 2.9 | 87.1 / 83.8 / 4.6 | 90.9 / 87.3 / 3.1 | 87.4 / 84.2 / 4.7 | 80.8 / 78.3 / 8.3 | 76.6 / 73.8 / 8.6 | 83.4 / 80.2 / 4.3 | 79.4 / 75.8 / 7.5 |
| 2 steps, 0.04 s | 92.0 / 87.3 / 3.5 | 91.8 / 86.9 / 2.1 | 91.7 / 88.2 / 5.4 | 92.8 / 87.7 / 3.7 | 89.8 / 85.8 / 5.6 | 89.8 / 86.0 / 5.8 | | |
| 3 steps, 0.06 s | 92.0 / 88.0 / 3.0 | 90.9 / 85.4 / 2.3 | 92.2 / 88.3 / 4.2 | 93.0 / 87.5 / 2.7 | 89.8 / 85.5 / 6.8 | 89.8 / 84.0 / 5.9 | 91.1 / 86.3 / 4.7 | 89.9 / 85.0 / 3.9 |
| 5 steps, 0.1 s | 83.8 / 77.9 / 7.1 | 75.3 / 70.3 / 9.3 | 89.3 / 83.4 / 5.6 | 93.1 / 89.4 / 4.2 | 89.5 / 83.2 / 6.6 | 89.5 / 85.0 / 7.3 | 88.3 / 82.3 / 6.5 | 91.3 / 86.2 / 5.2 |
| 7 steps, 0.14 s | 74.9 / 65.8 / 14.4 | 71.4 / 66.3 / 18.6 | 83.0 / 73.3 / 8.6 | 87.5 / 82.2 / 9.0 | 84.1 / 75.5 / 9.7 | 87.0 / 81.5 / 9.9 | 79.9 / 70.8 / 9.0 | 87.7 / 81.6 / 9.3 |

How often each walk's walk-up stops with the item within 50 mm ahead and 25 mm to the side (0132, 0134): walk C
82.8, 81.3, 77.5, 48.4, 50.7%; `a2` 94.0, 97.8, 98.5, 98.9, 96.2%; `f` 81.5, 95.1, 95.5, 97.7, 97.8%; the Late8
walk 70.3, -, 90.7, -, 97.8%.

The pair named for each lateness, by 0135's rule (most picked up among the four walks with the kept late grab or
with seed 2; a lead of under two points goes to the walk earlier in the list and to the kept late grab):

| Readings late by | Pair named | Picks up / holds | What led, and by how much | In 0134 |
|---|---|---|---|---|
| 0 | walk C, kept late grab | 89.2 / 85.9% | `a2` with the kept grab, by 1.7 | the same |
| 0.04 s | walk C, kept late grab | 92.0 / 87.3% | `a2` with the Late8 grab, by 0.8 | the same |
| 0.06 s | walk C, kept late grab | 92.0 / 88.0% | `a2` with the Late8 grab, by 1.0 | the same |
| 0.1 s | **`a2`, Late8 grab** | 93.1 / 89.4% | nothing | `a2`, kept late grab (89.3 / 83.4%) |
| 0.14 s | `a2`, Late8 grab | 87.5 / 82.2% | the Late8 walk with it, by 0.2 | `a2`, Late8 seed 1 (88.1 / 81.0%) |

**The 0.1 s row changes**: `a2` with the Late8 grab picks up 3.8 points more than with the kept late grab and holds
6.0 more. The Late8 walk with the same grab is next, 1.8 behind (91.3 / 86.2%).

## What it shows

- **Seed 2 picks up more than seed 1 in 13 of the 17 new cells**, and in every cell up to 0.06 s (by 1.6 to 11.5
  points). The four where it does not are walk C at 0.1 and 0.14 s, `f` at 0.14 s and the Late8 walk at 0.14 s, by
  0.4 to 4.0.
- **On time it costs two to four points against the kept late grab**, not seed 1's 6 to 16: 87.1 against 89.2 after
  walk C, 87.4 against 90.9 after `a2`, 76.6 against 80.8 after `f`, 79.4 against 83.4 after the Late8 walk.
- **After `a2` it is within a point of the kept grab at 0.04 and 0.06 s** (92.8 and 93.0 against 91.7 and 92.2
  picked up; 87.7 and 87.5 against 88.2 and 88.3 held) **and ahead from 0.1 s.** One walk and one grab, `a2` with
  seed 2, are within two points of the best pair at every lateness but on time, where they are 3.5 behind.
- **After walk C at 0.14 s it is worse than either other grab**: 71.4% picked up and 18.6% fall (the kept grab 74.9
  and 14.4; seed 1 75.4 and 14.3). I have not looked at why. Walk C's walk-up reaches the item in half the tries
  there, and nothing recommends walk C at that lateness.
- At 0.14 s the three late walks with seed 2 are within 0.7 of each other (87.5, 87.0, 87.7 picked up; 82.2, 81.5,
  81.6 held), and within 1.8 of the same walks with seed 1. Which seed of the grab is used matters less there than
  that it is a Late8 grab.

## Kept and named, by the rules of 0135 written before the read

- Nothing kept or named changes. The name of the Late8 grab stays with seed 2 and `walk_late8_crawl_a3` stays not
  named, as the rule said whatever these showed.
- The table's pair at 0.1 s is now `a2` with `grab_site_blind_reach_late8_d_b`. `a2` itself is still not named by
  any rule: it is my recommendation (0132), and `walk_late_crawl_f` at 2,000 carries the slow-bus walk's name.

## Exports

Both seeds of the Late8 grab at 1,000, task `Scorbi-Grab-Site-Blind-Reach-Late8`, 55 inputs and 15 outputs, in
`/workspace/dev/d12/export/` (`grab_blind_reach_late8_d_b`, `grab_blind_reach_late8_d`), each with `policy.onnx`,
`policy.json`, `vectors.json` and `source.json`. Whether each matches its network on the orb, and where it is on
Drive, is in `training/SESSION-2026-12-d.md`.

## Predictions of 0135

| Prediction | How sure | Result |
|---|---|---|
| Seed 2 picks up more than seed 1 in 10 or more of the 17 new cells. | 60% | **Right**: 13. |
| After walk C's walk-up on time it picks up under 89.2%. | 65% | **Right**: 87.1%. |
| After `a2`'s walk-up on time it picks up 85% or more. | 55% | **Right**: 87.4%. |
| After walk C's walk-ups at 0, 2 and 3 steps it leads the kept late grab by two points in none. | 80% | **Right**: it is behind in all three (by 2.1, 0.2, 1.1). |
| After `f`'s walk-up at five steps it picks up 89.5% or more. | 50% | **Right**, by one robot: 917 of 1,024, 89.55%. |
| After `f`'s walk-up at seven steps it picks up 87% or more. | 60% | **Right**, by one robot: 891 of 1,024, 87.01%. |
| After `walk_late8_crawl_a3`'s at seven steps: 87% or more. | 60% | **Right**: 87.7%. |
| After walk C's at seven steps it picks up under 78%. | 70% | **Right**: 71.4%. |

Eight of eight, two of them by a single robot. **What would have counted as wrong** did not happen: seed 2 picks up
more than seed 1 in most cells, so the name did not move on 0.4 of a point alone. It did happen in the cells that
decided the name: at 0.14 s seed 1 picks up more after all four walks (by 0.6 to 4.0).

## Not known

- The board's time to read 15 servos. Every row is one guess at it.
- Whether a third seed of the Late8 grab would look like seed 2 or like seed 1 on time. After a walk-up the two seeds differ by
  1.7 to 11.5 points there.
- Why seed 2 falls in 18.6% of tries after walk C's walk-up at 0.14 s.
- Anything on the real robot.
