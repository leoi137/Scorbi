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

## Results, 12 December 01:45 UTC

Only W22 and C3 ran. W23 was stopped at about update 400 and W22b, W23b and W24 were not run: their lanes went to
request 21 (0104). The folder `2026-12-11_23-39-04_flat_rest2_site_crawl2_calm_exact_low_a` is that stump, not a run.

| Run | walked, of 16 | near, of 16 | robots walking, of 512 | Flat, of 736 | Cone, of 288 | Stop, of 384 |
|---|---|---|---|---|---|---|
| C (W20), live | 15 | 8 | 493 | 736 | 288 | 384 |
| W22 `..._calm_exact_low_b` | 15 | 4 | 500 | 736 | 288 | 384 |

W22 at 0.02 m/s: forward 32, backward 23, left 30, right 31 robots of 32. Where it walks it moves at 1.1 to 1.6
times the asked (C: 1.0 to 1.6). Its house test stopped with a Warp CUDA error 700: it ran beside the carry and the
pit run, with no room left on the GPU. Run again alone behind the lock; the number goes to 0104's results.

C3 `carry_match_c_a` at 1,000: kept 82.7% at 10 s and 60.8% at 20 s, no falls, claw torque 0.062 N·m. By command at
10 s: stand 96%, forward 0.36 mph 91%, forward 0.7 mph 87%, backward 98%, sideways 91%, turn left 64%, turn right
62%, forward with a turn 71%. At 20 s: sideways 57%, the turns 18% and 17%, forward with a turn 33%.

| Prediction | How sure | Held? |
|---|---|---|
| W22 walks 15 of the 16 or more and is near the asked on 8 or more. | 45% | **No**: 15 and 4. |
| W22 walks backward and left at 0.02 m/s with 29 of 32 robots or more each. | 40% | **No**: 23 and 30. |
| W22 keeps the flat test whole, the 288 and the stop. | 60% | **Yes**: 736, 288, 384. |
| W23 within 2 commands of W22. | 55% | **Not run.** |
| W22b walks as many of the 16 as W22 or more. | 50% | **Not run.** |
| C3 keeps 84% or more at 10 s. | 45% | **No**: 82.7%. |
| C3 at 20 s: both turns under 60%. | 80% | **Yes**: 18% and 17%. |
| W24 walks 14 of the 16 or more and is near the asked on 7 or more. | 50% | **Not run.** |

**Read.**

- **Asking for the bottom more often keeps the bottom and loosens the speed.** W22 has more robots walking the
  slowest commands than C (500 against 493) and is near the asked on half as many (4 against 8). One seed, 1,000
  updates. It does not beat C; C stays the walk. The trade between crawling at all and crawling at the asked speed
  is still open: the next thing to try is the share of the asked back under 0.03 m/s only.
- **The carry keeps the same on every walk put under it**: 82.7% on C, 82.4% on W9, 87.1% on the old walk at 10 s;
  60.8%, 62.4%, 70.4% at 20 s. The turns lose the item whichever walk turns. The carry is not a matter of the walk.
