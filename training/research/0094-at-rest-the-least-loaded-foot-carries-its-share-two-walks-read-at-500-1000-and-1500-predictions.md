# 0094 · At rest the least loaded foot carries its share; two walks read at 500, 1,000 and 1,500 updates; predictions

11 December 2026, 09:40 UTC. Instance 64350780. GPU hours of session 2026-12-b: 23.6 of 42. The GPU sat idle from
08:50 UTC (the walks' tests done) to 09:38; `sit_tidy_b` alone ran beside it.

## Why

0092: a reward that counts feet touching was satisfied by a touch, and 1,500 updates with more standing wore the
fast walk away. Two things are changed, and the wear is watched as it happens.

## What is new

- `feet_share_at_rest`: told to stand, 2 a second times the least loaded foot's force as a share of a quarter of what
  the four carry together. A foot that carries nothing pays nothing. At the start it reads 0.
- `stance_at_rest` at 1 a second (0092: 0.5).
- Tasks `Scorbi-Velocity-Rough-Rest2` (told to stand 20% of the time) and `-Rest2-Rare` (10%, as the kept walk).
  No `uneven_feet`: one thing at a time.
- The flat test at 500, 1,000 and 1,500 updates, to take the earliest walk that rests on four feet and still walks.

## Runs: from the kept walk at 4,000, 1,500 updates, seed 1

- **W3. `rough_rest2_a`**: `-Rest2`. **W4. `rough_rest2_rare_a`**: `-Rest2-Rare`.

| Prediction | How sure |
|---|---|
| W3 at some tested point rests on four feet in 29 of 32 tries or more. | 60% |
| W4 the same. | 50% |
| At that point the same walk still passes the whole flat test (736 of 736). | 35% |
| W4 keeps the fast walk better than W3 at 1,500 (forward 0.8 mph: more m/s). | 60% |
| Both at 1,500 get under 0.30 m/s of 0.36 at 0.8 mph (the kept walk 0.33). | 65% |

**What would count as wrong.** Four feet in training's reward and three in the test again: then the difference is
between the contacts trained on and tested on, and the rest is to be trained on the flat test's contacts. No point
with both four feet and the whole flat test: then resting cannot be bought on this task without paying with the fast
walk, and the stand at rest stays the website's job, which it does.
