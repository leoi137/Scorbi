# 0085 · The turns: how much slower keeps the item; and the carry on the new grab's holds; predictions

10 December 2026, 23:50 UTC. Instance 64350780. GPU hours of session 2026-12-b: 13.8 of 42.

U, V and X (0084) are training; all three new tasks trained in their 5-update trials.

## Why

0083: the carry keeps 90 to 98% on commands without a turn and 51 to 73% turning at 1 rad/s.

## What is new

`check_carry.py --turn_scale`: every turning command times this. Nothing else; the runs below use tasks that exist.

## On the lane U leaves (about 00:20 UTC)

1. T (`carry_firm_fine_site_a`) tested again with the turns at 0.5 rad/s and at 0.7 rad/s (`test_turn05.json`, `test_turn07.json`).
2. **Y. `carry_match_sitef_a`:** `Scorbi-Carry-Net-Site-Match` on the held states of `grab_site_fine_a` (U, the grab at
   2 ms on the website's contacts), 1,000 updates, seed 1; tested on those states. A grab and a carry both made at the
   website's settings. Skipped if U's test leaves no file of held states.

## On the lanes V and X leave (about 00:50 UTC)

- **`carry_firm_fine_site_b`:** T with seed 2. T (a's holds) kept 82.6% and S (b's holds) 78.3%: the grab, or the seed?
- **`carry_match_site_a`:** `Scorbi-Carry-Net-Site-Match` on a's holds: T with the website's item contacts, as X is to S.

| Prediction | How sure |
|---|---|
| T with the turns at 0.5 rad/s: both turns kept in 85% or more (at 1 rad/s: 51 and 73%). | 55% |
| T with the turns at 0.7 rad/s: both turns kept in 75% or more. | 45% |
| Y: kept over all items above S (78.3%). | 50% |
| `carry_firm_fine_site_b`: within 4 points of T (82.6%). | 65% |
| `carry_match_site_a`: above T. | 45% |

**What would count as wrong.** At 0.5 rad/s the turns lose as many: it is not how fast the robot turns but that the
walk's turning gait shakes the claw at any rate, and a slower A and D on the website would not help; the walk's turn
would need a touch-up with an item held. Seed 2 of T lands near S: the 4 points between T and S were the seed, and
whose grab it was does not matter.
