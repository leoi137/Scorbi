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

## Results, 11 December 13:40 UTC: the four-footed rest comes again every time; the fast backward walk comes and goes

Flat test at 500 / 1,000 / 1,500 updates of each run (the kept walk at 4,000: 736 passed, 0 of 32 on four feet;
W4 at 1,500: 736, 32 of 32):

| | W5 `rough_rest2_rare_b` (seed 2) | W6 `rough_rest2_rare_even_a` (on W4, even) | W7 `rough_rest2_rare_a2` (W4 trained on) |
|---|---|---|---|
| Told to stand, four feet down, of 32 | 0 / 32 / 32 | 32 / 32 / 32 | 32 / 32 / 32 |
| Shoved while standing | 0 / 32 / 32 | 32 / 32 / 32 | 32 / 32 / 32 |
| Flat test passed, of 736 | 735 / 722 / 719 | 704 / 704 / **736** | 733 / 706 / **736** |
| What failed | fast curve; then 0.8 mph and backward 0.7 mph (stands) | backward 0.7 mph; none | backward 0.7 mph; none |
| Forward 0.8 mph, m/s of 0.36 | 0.32 / 0.30 / 0.27 | 0.33 / 0.34 / 0.27 | 0.33 / 0.28 / 0.32 |
| Feet's shares furthest apart at 0.06 m/s | 0.48 / 0.49 / 0.47 | 0.47 / 0.25 / 0.38 | 0.50 / 0.40 / 0.39 |
| at 0.12 m/s (W4: 0.28) | 0.39 / 0.31 / 0.31 | 0.27 / 0.19 / 0.17 | 0.28 / 0.25 / 0.29 |
| at 0.7 mph | 0.14 / 0.10 / 0.07 | 0.13 / 0.02 / 0.11 | 0.06 / 0.16 / 0.04 |
| Body at rest (the stance is 73.5 mm) | 63.4 mm | 63.7 mm | 63.7 mm |
| House ground at 1,500: falls of 4,096, mean speed (kept: 846, 0.161; W4: 846, 0.149) | 719, 0.136 | 1,072, 0.153 | 892, 0.152 |

| Prediction | How sure | Result |
|---|---|---|
| W5 at 1,500 rests on four feet in 29 of 32. | 50% | **Right.** 32, and already at 1,000. |
| W5 at 1,500 passes the whole flat test. | 60% | **Wrong.** 719: 15 of 32 stand still told backward 0.7 mph, 2 told 0.8 mph. |
| W6 at 1,500 still rests on four feet. | 70% | **Right.** 32 at every point. |
| W6 at 1,500: shares at 0.12 m/s within 0.15. | 50% | **Missed, narrowly.** 0.17, from W4's 0.28. |
| W6 at 1,500 passes the whole flat test. | 50% | **Right.** 736. |
| W7 at its 1,500 rests on four feet. | 75% | **Right.** |
| W7 there passes the whole flat test. | 55% | **Right.** 736 (729 on training's contacts). |
| W7 rests nearer the stance (over 66 mm). | 45% | **Wrong.** 63.7 mm, as W4. |

- **The rest reward is a recipe, not a lucky checkpoint**: both seeds, W4 trained on, and W4 with the even cost all
  rest on four feet, shoved or not, at every point once it has come.
- **It rests in the walk's crouch, 10 mm under the stance, and stays there.** `stance_at_rest` at 1 a second does not
  lift it. The website's stand at rest still has that to give.
- **Backward at 0.7 mph is the command that comes and goes** (W6 at 500 and 1,000, W7 at 1,000, W5 at 1,500), as it
  did in the kept run (its 1,000, 5,000 and 6,000). Which checkpoint passes the whole test is partly when one looks.
- **The even cost evens the middle of the range and costs elsewhere**: at 0.12 m/s 0.28 to 0.17, but 0.8 mph falls
  to 0.27 m/s and the house ground to 1,072 falls. Its best gait was at 1,000 (0.25, 0.19, 0.02), where it could not
  walk backward fast.
- **The walk to offer is W4 at 1,500**: the whole flat test on both contacts, 0.32 m/s at 0.8 mph, the house ground as
  the kept walk. It is not more fluid than the kept walk (0.28 apart at 0.12 m/s against 0.21).
