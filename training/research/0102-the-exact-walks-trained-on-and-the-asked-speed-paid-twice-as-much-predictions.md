# 0102 · The exact walks trained on, and the asked speed paid twice as much; predictions

11 December 2026, 21:37 UTC. Instance 64350780. GPU hours of session 2026-12-b: 35.5 of 42.

## Why

0101: the walks paid for the asked speed and no more crawl at 1.0 to 1.6 times the asked, from 1.5 to 2.6, after
1,000 updates. Every line of this session got better on its second 1,000 (0099). Whether more of the same or more
pay closes the rest is one run each.

## Runs

All 1,000 updates from the parent's update 1,000; each then trained on by itself for 1,000 more with its unchanged
task and seed (W20c, W19c, W21b).

- **W20b. `flat_rest2_site_crawl2_calm_exact_b2`**: W20 trained on, task -Calm-Exact, seed 2.
- **W19b. `flat_rest2_site_crawl2_calm_exact_a2`**: W19 trained on, seed 1.
- **W21. `flat_rest2_site_crawl2_calm_exact4_b`**: from W20, new task -Calm-Exact4 (`near_asked_speed` and
  `near_asked_turn` paid 4 a second, not 2), seed 2. W20b is its control: the same parent, seed and updates.
  5 updates with 512 robots first.

| Prediction | How sure |
|---|---|
| W20b walks 15 of the 16 or more and is near the asked on 10 or more (W20: 15 and 8). | 50% |
| W19b walks 14 of the 16 or more (W19: 13). | 50% |
| W21 is near the asked on 2 commands more than W20b, or more. | 45% |
| W21 walks fewer of the 16 than W20b. | 45% |
| All three keep the flat test whole and the stop at 350 of 384 or more. | 55% |
| Each second stage is near the asked on as many as its first, or more. | 60% |

**What would count as wrong.** W20b no nearer and W21 standing still at the bottom: the last of the overshoot is
not a matter of pay, and 1.2 to 1.4 times at a crawl is where this walk's shortest step puts it.
