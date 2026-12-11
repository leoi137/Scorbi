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

## Results, 11 December 11:40 UTC: W4 rests on four feet at 1,500 and still walks

W3 `2026-12-11_09-41-06_rough_rest2_a` (told to stand 20%) and W4 `2026-12-11_09-41-08_rough_rest2_rare_a` (10%).
Flat test, 32 tries a command:

| | Kept walk, 4,000 | W3 at 500 / 1,000 / 1,500 | W4 at 500 / 1,000 / 1,500 |
|---|---|---|---|
| Flat test passed, of 736 | 736 | 671 / 704 / 611 | 685 / 736 / **736** |
| Told to stand: all four feet down, of 32 | 0 | 0 / 0 / 0 | 0 / 0 / **32** |
| Shoved while standing: the same | 0 | 0 / 0 / 0 | 0 / 0 / **32** |
| Forward 0.8 mph (0.36 m/s): got | 0.33 | 0.29 / 0.30 / **0.00** | 0.30 / 0.33 / 0.32 |
| Backward 0.7 mph: got | 0.27 | 0.24 / 0.00 / 0.02 | 0.09 / 0.27 / 0.23 |
| Same test on training's contacts, passed | 736 | 735 / 704 / 646 | 721 / 736 / 736 |
| House ground at 1,500: falls of 4,096, mean speed told 0.18 | 846, 0.161 | 845, 0.139 | 846, 0.149 |
| Feet's shares at 0.06 m/s, furthest apart, at 1,500 | 0.45 | 0.66 | 0.41 |
| at 0.12 m/s | 0.21 | 0.39 | 0.28 |

W4 at 1,500 rests with the body at 63.8 mm (the kept walk 62.2, the stance 73.5), leg joints fl -0.04 0.96 2.71,
fr 0.01 0.65 2.71, rl 0.03 0.62 2.71, rr 0.07 0.82 2.44: four feet down, a crouch, and not yet the stance.

| Prediction | How sure | Result |
|---|---|---|
| W3 at some tested point rests on four feet in 29 of 32. | 60% | **Wrong.** None at any point. |
| W4 the same. | 50% | **Right.** 32 of 32 at 1,500, and shoved; none at 500 or 1,000. |
| At that point the whole flat test passes. | 35% | **Right.** 736 of 736 on both contacts. |
| W4 keeps the fast walk better than W3 at 1,500. | 60% | **Right.** 0.32 m/s against 0.00. |
| Both at 1,500 under 0.30 m/s at 0.8 mph. | 65% | **Wrong for W4** (0.32); W3 stands still. |

- **A walk that rests on four feet and passes everything the kept walk passes**: W4 at 1,500. The house ground is no
  worse in falls and 7% slower.
- **Told to stand 20% of the time is what wears the fast walk away**, twice now (W2, W3: "forward 0.8 mph" answered
  by standing). At 10% it holds.
- **Four feet came between 1,000 and 1,500 updates, all at once** (0 of 32, then 32 of 32). One seed, and the last
  checkpoint: whether it holds with more updates or another seed is not known. 0095.
- The slow walk still limps (0.41 apart at 0.06 m/s).
