# 0135 · The second seed of the grab trained to 0.16 s, after every walk-up; tests only; predictions

19 December 2026, 05:09 UTC. Instance 64350780, session 2026-12-d. Written after wave d11 (0133) was read at 05:05
UTC and scored in 0134, and before any test below. The GPU has been idle since 04:54 UTC.

## Why

- By 0133's rule the name for a bus near 0.15 s moved to seed 2, `grab_site_blind_reach_late8_d_b` at 1,000 (0134).
- The table for the build has the Late8 grab after every walk-up for seed 1 only. Seed 2 was tried after `a2`'s
  walk-ups at five and seven steps and nowhere else. A named grab should have the table's numbers itself.
- After `a2`'s walk-up at 0.1 s seed 2 picks up 93.1%, 3.8 over the kept late grab. If that holds after the other
  walks, the 0.1 s row changes.
- No training. 0133 was the last training wave before the board's time to read its servos is measured, and that
  stands.

## Tests

`grab_site_blind_reach_late8_d_b` at 1,000, started from where walk-ups stopped (the same stop files as 0132 and
0134, 1,024 off-model robots each), with the walk-up's lateness:

| Walk | Readings late by |
|---|---|
| walk C | 0, 2, 3, 5, 7 steps |
| `walk_late_crawl_a2` | 0, 2, 3 (5 and 7 are in 0134) |
| `walk_late_crawl_f` at 2,000 | 0, 2, 3, 5, 7 |
| `walk_late8_crawl_a3` | 0, 3, 5, 7 |

Seventeen tests. **Controls:** the kept late grab and Late8 seed 1 from the same stop files with the same code
(0132, 0134). Code `4eb4c1e` in `/workspace/Scorbi_d10`: nothing changed.

## Predictions

"Picks up" is seed 2 after the walk-up named, at the walk-up's lateness.

| Prediction | How sure |
|---|---|
| Seed 2 picks up more than seed 1 in 10 or more of the 17 new cells. | 60% |
| After walk C's walk-up on time it picks up under 89.2% (the kept grab; seed 1: 81.2%). | 65% |
| After `a2`'s walk-up on time it picks up 85% or more (seed 1: 83.3%; the kept: 90.9%). | 55% |
| After walk C's walk-ups at 0, 2 and 3 steps it leads the kept late grab by two points in none. | 80% |
| After `f`'s walk-up at five steps it picks up 89.5% or more (the kept: 89.5%; seed 1: 88.6%). | 50% |
| After `f`'s walk-up at seven steps it picks up 87% or more (seed 1: 88.8%). | 60% |
| After `walk_late8_crawl_a3`'s at seven steps: 87% or more (seed 1: 88.7%). | 60% |
| After walk C's at seven steps it picks up under 78% (seed 1: 75.4%; the kept: 74.9%). | 70% |

**What would count as wrong.** If seed 2 picks up less than seed 1 in most of the 17 cells, the name moved on 0.4 of
a point at seven steps and on nothing that reaches the fetch, and I say so.

**Keeper rules, before the read.**
- Nothing kept or named changes by this wave except the table's pairs. The name of the Late8 grab was decided in
  0134 and stays with seed 2 whatever these show; `walk_late8_crawl_a3` stays not named whatever these show.
- The table's Late8 column becomes seed 2's, the grab that carries the name; seed 1's numbers stay printed beside it
  and name no pair.
- For each lateness the pair named is the one that picks up most among the four walks with the kept late grab or
  with seed 2. A lead of under two points goes to the walk earlier in the list (walk C, `a2`, `f`, the Late8 walk)
  and to the kept late grab. This is 0133's rule with seed 2 in seed 1's place.
- If a row's pair changes from 0134's, 0136 says so and gives both.
