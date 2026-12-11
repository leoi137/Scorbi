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

