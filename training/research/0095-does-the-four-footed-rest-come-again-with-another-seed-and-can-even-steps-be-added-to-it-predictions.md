# 0095 · Does the four-footed rest come again with another seed, and can even steps be added to it; predictions

11 December 2026, 11:40 UTC. Instance 64350780. GPU hours of session 2026-12-b: 25.6 of 42. The GPU sat idle from
10:51 UTC (the walks' tests done) to 11:37: 0.8 h of each lane lost to a check every two hours.

## Why

0094: W4 (`rough_rest2_rare_a` at 1,500) rests on four feet and passes the flat test. It is one seed and its four
feet appeared in its last 500 updates. And the owner's third point, a walk that is not fluid, is untouched: at 0.06
and 0.12 m/s the feet's shares of the floor are 0.41 and 0.28 apart (the website's W is about 0.16 m/s).

## Runs, 1,500 updates each, flat test at 500, 1,000 and 1,500

- **W5. `rough_rest2_rare_b`**: W4's recipe from the kept walk at 4,000, seed 2.
- **W6. `rough_rest2_rare_even_a`**: from W4 at 1,500, task `Scorbi-Velocity-Rough-Rest2-Rare-Even`: W4's task and
  0092's `uneven_feet` (a cost of 2 a second times the spread of the feet's shares). In 0092 it halved the spread at
  0.12 m/s. Trained 5 updates with 512 robots.

| Prediction | How sure |
|---|---|
| W5 at 1,500 rests on four feet in 29 of 32 or more. | 50% |
| W5 at 1,500 passes the whole flat test. | 60% |
| W6 at 1,500 still rests on four feet in 29 of 32 or more. | 70% |
| W6 at 1,500: the feet's shares at 0.12 m/s within 0.15 of each other (W4: 0.28). | 50% |
| W6 at 1,500 passes the whole flat test. | 50% |

**What would count as wrong.** W5 on three feet: the rest is luck of the seed or of when training stops, and W4 is a
checkpoint to keep, not a recipe. W6 back on three feet or without its fast walk: the two rewards pull apart, and the
walk to offer the website is W4 as it is.

## Added 11:45 UTC, before any result: a third run, queued behind W5

- **W7. `rough_rest2_rare_a2`**: W4 trained on from 1,500 for 1,500 more updates of its unchanged task, seed 1. Starts
  by itself when W5's lane is done, so that lane does not wait for the next check.

| Prediction | How sure |
|---|---|
| W7 at its 1,500 (W4's 3,000) rests on four feet in 29 of 32 or more. | 75% |
| W7 there passes the whole flat test. | 55% |
| W7 rests nearer the stance than W4 (body over 66 mm; W4 63.8). | 45% |
