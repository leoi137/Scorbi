# 0086 · Two more carries on the holds of the grab made at 2 ms; predictions

11 December 2026, 00:35 UTC. Instance 64350780. GPU hours of session 2026-12-b: 14.5 of 42.

## Why

0084: `grab_site_fine_a` grabs as well as `grab_site_b` on the website, holds twice as hard, and loses 2 blocks before
any key where `grab_site_b` loses 4. With a carry that never saw its holds it loses 40 pencils of 63 in the lift. Y
(`carry_match_sitef_a`, 0085) is the first carry trained on its holds. One run of a pair is thin: the gate's two
seeds were 12 points apart (0077).

## Runs, on the lanes V and X of 0084 leave (about 00:50 UTC); no new code, both tasks have trained before

- **Z1. `carry_match_sitef_b`:** Y with seed 2: `Scorbi-Carry-Net-Site-Match` on the held states of `grab_site_fine_a`,
  1,000 updates.
- **Z2. `carry_ease_sitef_a`:** `Scorbi-Carry-Net-Site-Fine-Ease` on the same states, seed 1: the 0.4 rad lift brought in
  over 0.6 s. Its item contacts are 0.01 s, Y's 0.006 s: against Y two things differ. V and X (0084) say what each
  does on `grab_site_b`'s holds.

Each is tested at 2 ms on those states, and again with the turns at 0.5 rad/s.

| Prediction | How sure |
|---|---|
| Y: kept through the hand-over in 96% or more here (a carry on its own grab's holds). | 70% |
| Z1 within 5 points of Y over all items. | 65% |
| Z2: kept through the hand-over in 98% or more. | 45% |
| The best of Y, Z1, Z2 with the turns at 0.5 rad/s: kept in 92% or more over all items. | 55% |
| On the website, `grab_site_fine_a` with the best of them: 12 or fewer of 191 out of the claw before any key (with `carry_arm_site_b`: 46; `grab_site_b`'s pair: 11). | 60% |
| On the website, that pair at 1.0 rad/s: more than 167 of 191. | 40% |

**What would count as wrong.** A carry trained on these holds still drops the pencil in the lift: with the elbow at
-1.43 rad the lift has 0.09 rad of elbow left before the limit at -1.92 less what the arm adds, and the forearm cannot
stay level through it; then the lift has to be smaller for this grab, or the grab has to end with the elbow higher.

## Changed 01:40 UTC 11 December

Z2 `carry_ease_sitef_a` was stopped at about update 470 of 1,000, untested: V (0084) shows the eased lift worse than
the plain one on every line, and the lane is worth more to a second seed of X (0087). Its two predictions fall away.
Y and Z1 run on.

## Results (03:40 UTC 11 December; each at 2 ms in its own world, 1,022 tries from the held states of `grab_site_fine_a`, update 1,000)

| | Y `carry_match_sitef_a` | Z1 `carry_match_sitef_b` | X `carry_match_siteb_a` (`grab_site_b`'s holds, 0084) |
|---|---|---|---|
| Kept for the 10 s, turns at 1 rad/s | 79.4% | 80.2% | 87.1% |
| Kept through the hand-over | 97.7% | 97.8% | 98.1% |
| Block / pen / pencil | 84, 86 / 88 to 91 / 73 to 75% | 84, 86 / 83 to 94 / 83% | 94, 89 / 94 to 98 / 77 to 81% |
| Turn left / right | 38 / 72% | 40 / 59% | 77 / 69% |
| Kept, turns at 0.5 rad/s | 91.1% | 91.8% | 94.0% |
| Turn left / right at 0.5 rad/s | 84 / 94% | 87 / 94% | 96 / 98% |

No falls; 88 to 103% of the speed told.

| Prediction | Result |
|---|---|
| Y: kept through the hand-over in 96% or more (70%). | Right: 97.7%. |
| Z1 within 5 points of Y (65%). | Right: 0.8 points. Seeds of this recipe agree. |
| Z2 | Stopped (above). |
| The best of them with the turns at 0.5 rad/s: 92% or more (55%). | Wrong by a hair: 91.8%. |
| On the website (two predictions) | Asked: `grab_site_fine_a` with Z1. |

0085's on Y, "kept above S (78.3%)": right in number (79.4%), and empty: S in the same world keeps 84.8% (0087).
The pair made at 2 ms holds no better here than `grab_site_b`'s, and worse in a left turn.

## The website's test of the pair `grab_site_fine_a` with Z1 `carry_match_sitef_b` (about 03:50 UTC)

Kept 150 of 191 (block 52 of 64, pen 46 of 64, pencil 52 of 63); A and D 17 of 48, the other keys 133 of 143. Out of
the claw before any key: 8 (no block, 4 pens, 4 pencils), where the same grab with `carry_arm_site_b` lost 46. The
pen's drop fails (43 of 46). A and D at 0.5 rad/s: 157 of the 179 in the claw at the key.

| Prediction | Result |
|---|---|
| 12 or fewer of 191 out of the claw before any key (60%). | Right: 8. |
| That pair at 1.0 rad/s: more than 167 of 191 (40%). | Wrong: 150. The turns are worse. |

`grab_site_b` with `carry_arm_site_b` stays the website's pair.

