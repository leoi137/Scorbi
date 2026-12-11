# 0087 · Is X the network or its test world; and more seeds of it; predictions

11 December 2026, 01:40 UTC. Instance 64350780. GPU hours of session 2026-12-b: 15.6 of 42.

## Why

X `carry_match_siteb_a` (0084) keeps 87.1% where S kept 78.3%. X trained and was tested with the items' contacts at
the website's 0.006 s, S at 0.01 s. And one seed is one seed.

## Runs; no new code

On the lane Z2 leaves, now: **`carry_match_siteb_b`**: X with seed 2. Its test, and its test with the turns at 0.5 rad/s.

On the lane Y leaves (about 02:35 UTC), in this order:
1. Y and X each tested with the turns at 0.5 rad/s.
2. S and `carry_arm_site_b` tested in X's world (`Scorbi-Carry-Net-Site-Match`, `grab_site_b`'s held states): `test_match.json`.
3. **`carry_match_siteb_c`**: X with seed 3, and the same two tests.

| Prediction | How sure |
|---|---|
| `carry_match_siteb_b` within 5 points of X's 87.1%. | 60% |
| S in X's world: under 83% (most of X's gain is the network). | 50% |
| `carry_arm_site_b` in X's world, from holds it did not train on: under 80%. | 60% |
| X with the turns at 0.5 rad/s: 94% or more over all items; the pencil 90% or more. | 55% |
| X on the website with `grab_site_b`: more than 167 of 191. | 55% |
| X on the website: 3 or fewer sticks dropped standing before the key (S: 1; `carry_arm_site_b`: 7). | 65% |

**What would count as wrong.** S reaches 87% in X's world: the gain was the test world, training on the stiffer
contacts adds nothing, and X on the website will sit at S's 161. Seed 2 lands near 78%: X was a lucky seed.
