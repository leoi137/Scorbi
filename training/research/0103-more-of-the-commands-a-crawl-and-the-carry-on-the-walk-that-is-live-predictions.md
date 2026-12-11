# 0103 · More of the commands a crawl, and the carry on the walk that is live; predictions

11 December 2026, 23:38 UTC. Instance 64350780. GPU hours of session 2026-12-b: 37.6 of 42. The last runs of the session.

## Why

0102: trained on, the walks paid for the asked speed stop walking the slowest commands again. The website found the
same in C itself: a left sidestep at 0.03 m/s and a right turn of 0.10 rad/s stand still. If standing at the bottom
is cheap, the one lever not yet pulled is how often the bottom is asked for. And C is live since 22:44 UTC: the
carry network holds the walk before it (0098: with W9 inside it kept less than with the old walk).

## Runs

- **W22. `flat_rest2_site_crawl2_calm_exact_low_b`**: from C at 1,000, 1,000 updates of new task -Calm-Exact-Low (35
  commands in 100 a crawl, not 20; nothing else), seed 2. Then trained on by itself for 1,000 more (W22b,
  `..._exact_low_b2`). 5 updates with 512 robots first.
- **W23. `flat_rest2_site_crawl2_calm_exact_low_a`**: the same with seed 1. Then W23b (`..._exact_low_a2`).
- **C3. `carry_match_c_a`**: `Scorbi-Carry-Net-Site-Match` with C frozen inside, held states of `grab_site_b`,
  1,000 updates, seed 1; tests of 10 s and 20 s. As C2 (0098) but for the walk.
- **W24. `flat_rest2_site_crawl2_calm_exact_c`**: C's own recipe (-Calm-Exact from B at 1,000) with seed 3, in the
  carry's lane after it. C is one seed of two that differ (15 and 13 commands walked).

| Prediction | How sure |
|---|---|
| W22 walks 15 of the 16 or more and is near the asked on 8 or more (C: 15 and 8). | 45% |
| W22 walks backward and left at 0.02 m/s with 29 of 32 robots or more each (C: 17 and 30). | 40% |
| W22 keeps the flat test whole, the 288 and the stop at 350 of 384 or more. | 60% |
| W23 within 2 commands of W22 on the 16. | 55% |
| W22b walks as many of the 16 as W22 or more: with more of the bottom asked for, training on no longer takes it away. | 50% |
| C3 keeps 84% or more at 10 s (C2 on W9: 82.4%; X on the old walk: 87.1%). | 45% |
| C3 at 20 s: both turns under 60%. | 80% |
| W24 walks 14 of the 16 or more and is near the asked on 7 or more. | 50% |

**What would count as wrong.** W22 standing at 0.02 m/s as C's trained-on lines do: how often the bottom is asked
for is not the lever either, and the bottom needs a reward of its own (the share of the asked, back under 0.03 m/s
only). C3 at 10 s under 80%: each new walk costs the carry more, and the carry has to be trained with its walk,
not on it.
