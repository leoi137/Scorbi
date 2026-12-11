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

## The website's test of X `carry_match_siteb_a` (about 01:45 UTC 11 December; `grab_site_b` grabbing, 64 tries an item, 8 a key)

| | Block | Pen | Pencil | All | A and D | Other keys | Out of the claw before any key |
|---|---|---|---|---|---|---|---|
| X `carry_match_siteb_a` | 51 of 63 | 57 of 64 | 54 of 64 | 162 of 191 | 28 of 48 | 134 of 143 | 4 (3 blocks, 1 pen) |
| `carry_arm_site_b` | 53 of 63 | 60 of 64 | 54 of 64 | **167 of 191** | 32 of 48 | 135 of 143 | 11 (4 blocks, 2 pens, 5 pencils) |
| S `carry_firm_fine_siteb_a` | 52 of 63 | 56 of 64 | 53 of 64 | 161 of 191 | 27 of 48 | 134 of 143 | 5 (4 blocks, 1 pen) |

X's drops pass on all three items (51 of 51, 57 of 57, 52 of 54). A and D only at 0.5 rad/s: 166 of 191, which is 166
of the 185 in the claw at the key (`carry_arm_site_b`: 167 of 178).

| Prediction | Result |
|---|---|
| X on the website with `grab_site_b`: more than 167 of 191 (55%). | **Wrong: 162.** |
| X on the website: 3 or fewer sticks dropped standing before the key (65%). | Right: 1 pen, no pencil. |

**What this says.** The website's items have had the 0.006 s contacts all along, and there S and X differ by one
item: the 9 points between them here are this test's world, as written above under "wrong". Five carries of four
recipes now stand at 161 to 167 of 191 on the website, beside the script's 161. **The carry's recipe is no longer what
decides the count; the turn rate is** (0085). What the recipes do change is where the items go: trained on the holds
of its own grab, a carry stops dropping sticks in the lift and passes the drops, and then loses as many more in the
turns.

`carry_match_siteb_c` (seed 3) is not run, and `carry_match_siteb_b` (seed 2) was stopped 12 minutes in, at about
update 85: further seeds of a recipe that ties cannot move the count, and with one run fewer on the GPU the two
carries on `grab_site_fine_a`'s holds (0085, 0086) finish sooner. The seed prediction falls away. The cross-tests stay.

## The cross-tests (03:40 UTC): three carries in one world (`Scorbi-Carry-Net-Site-Match`, 2 ms, `grab_site_b`'s held states, 1,021 tries)

| | Kept | Turn left / right | Pencil | On the website |
|---|---|---|---|---|
| `carry_arm_site_b` | **88.9%** | 80 / 86% | 77 to 88% | 167 of 191 |
| X `carry_match_siteb_a` | 87.1% | 77 / 69% | 77 to 81% | 162 |
| S `carry_firm_fine_siteb_a` | 84.8% | 65 / 72% | 72 to 73% | 161 |

X with the turns at 0.5 rad/s: 94.0%; left 96%, right 98%; pen 100%, pencil 84 to 92%.

| Prediction | Result |
|---|---|
| S in X's world: under 83% (50%). | Wrong: 84.8%. Of the 9 points between S and X, 6.5 were the world. |
| `carry_arm_site_b` in X's world, from holds it did not train on: under 80% (60%). | **Wrong: 88.9%, the best of the three**, as on the website. |
| X with the turns at 0.5 rad/s: 94% or more; the pencil 90% or more (55%). | Half: 94.0%; the pencil 84 to 92%. |

**Worth keeping: this world now ranks the three carries as the website does.** A carry is to be tested here in
`Scorbi-Carry-Net-Site-Match` at 2 ms on the held states of the grab the website uses, whatever it trained in. It
still shows less of the turns' loss than the website does (here 80 to 86% for `carry_arm_site_b`, there 32 of 48).

