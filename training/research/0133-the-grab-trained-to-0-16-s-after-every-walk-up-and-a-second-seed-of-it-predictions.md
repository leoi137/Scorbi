# 0133 · The grab trained to 0.16 s, after every walk-up; and a second seed of it; predictions

19 December 2026, 04:14 UTC. Instance 64350780, session 2026-12-d. Written after wave d10 (0131) was read at 04:10
UTC and before any run or test below; d10's results are 0132. The GPU had been idle since 04:06 UTC.

## Why

- **At 0.14 s the grab is what gives way, not the walk-up.** With readings seven steps late `walk_late_crawl_a2` and
  `walk_late_crawl_f` still stop with the item within 50 and 25 mm in 96 and 98% of walk-ups, and the kept late grab
  after them picks up 83 and 84% (89% at five steps). Alone on the boxes it holds 78% at seven steps (90% at five)
  and falls in 9%.
- **`grab_site_blind_reach_late8_d`, trained with readings 0 to 8 steps late, holds 87% at seven steps and falls in
  4%**, and is named for a bus near 0.15 s by 0131's rule: one run. It has not been tried after a walk-up.
- `walk_late8_crawl_a3` was not named: after its walk-up at seven steps (98%) the kept late grab picks up 80%, where
  the rule asked 85%. That grab was the one not trained for seven steps.
- This is the last wave I queue before the board's time to read its servos is measured. What is left to train
  depends on that number.

## Tests (no training)

`grab_site_blind_reach_late8_d` started from where walk-ups stopped (the stops of 0111, 0122, 0127, 0129 and 0131, 1,024
off-model robots each), with the same lateness as the walk-up:

| Walk | Readings late by |
|---|---|
| walk C | 0, 2, 3, 5, 7 steps |
| `walk_late_crawl_a2` | 0, 2, 3, 5, 7 |
| `walk_late_crawl_f` at 2,000 | 0, 2, 3, 5, 7 |
| `walk_late8_crawl_a3` | 5, 7; and new walk-ups on time and at 3, each with both grabs after |

## Run

| Run | Task | From | Updates, seed |
|---|---|---|---|
| `grab_site_blind_reach_late8_d_b` | `Scorbi-Grab-Site-Blind-Reach-Late8` | `grab_site_blind_reach_late_d` at 1,000 | 1,000, seed 2 |

Tested as seed 1 (boxes at 0, 5 and 7 steps late, the tolerance reach test) and after `a2`'s walk-ups at 5 and 7.
Code `4eb4c1e` in `/workspace/Scorbi_d10`: nothing changed.

## Predictions

"Picks up" is after the walk-up named, with the grab named, at the walk-up's lateness.

| Prediction | How sure |
|---|---|
| After `a2`'s walk-up at seven steps the Late8 grab picks up 88% or more (the kept late grab: 83.0%). | 55% |
| After `f`'s at seven steps: 88% or more (84.1%). | 50% |
| After `walk_late8_crawl_a3`'s at seven steps: 88% or more (79.9%). | 45% |
| After each of walk C's, `a2`'s and `f`'s walk-ups at seven steps the Late8 grab falls less often than the kept late grab did (14.4, 8.6, 9.7%). | 65% |
| After `a2`'s walk-up at five steps the Late8 grab picks up 87.3% or more (the kept: 89.3%). | 65% |
| After walk C's walk-up on time the Late8 grab picks up under 89.2% (the kept). | 60% |
| After walk C's walk-ups at two and at three steps it picks up 90% or more (the kept: 92.0 and 92.0%). | 50% |
| `walk_late8_crawl_a3`'s walk-up on time reaches 90% or more within 50 and 25 mm (`a2`: 94.0%). | 50% |
| Seed 2 holds 85% or more of the boxes at seven steps late (seed 1: 86.6%). | 55% |
| Seed 2 holds 88% or more in the tolerance reach test (seed 1: 87.6%; the kept: 90%). | 40% |
| Seed 2 holds 87% or more on time (seed 1: 87.2%). | 50% |

**What would count as wrong.** If after the walk-ups at seven steps the Late8 grab picks up no more than two points
over the kept late grab, what it gains alone on the boxes does not reach the fetch, and its name means little.

**Keeper rules, before the read.**
- Nothing kept or named for a bus up to 0.1 s changes.
- `grab_site_blind_reach_late8_d` keeps its name for a bus near 0.15 s; it becomes "repeated" if seed 2 holds 82.9%
  or more at seven steps late (five points over the kept late grab's 77.9%) and 87.0% or more in the tolerance reach
  test. If seed 2 meets both and seed 1 does not hold more than it at seven steps, the name goes to seed 2.
- `walk_late8_crawl_a3` is named for a bus near 0.15 s, one run, only if the Late8 grab after its walk-up at seven
  steps picks up 85% or more and at least as much as after `a2`'s and after `f`'s with the same grab.
- The table of 0132 gets a column for the Late8 grab. For each lateness the pair named is the one that picks up
  most; a lead of under two points goes to the walk earlier in the list (walk C, `a2`, `f`, the Late8 walk) and to
  the kept late grab.
