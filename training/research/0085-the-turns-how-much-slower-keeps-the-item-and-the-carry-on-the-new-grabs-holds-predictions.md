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

## Results: the turns (00:15 UTC 11 December)

**Here: T `carry_firm_fine_site_a`, 1,019 tries at 2 ms, the turning commands scaled.**

| Turns at | Turn left | Turn right | Forward and turn | All commands | Pen | Pencil | Block |
|---|---|---|---|---|---|---|---|
| 1 rad/s (0083) | 51% | 73% | 69% | 82.6% | 91 to 92% | 61 to 71% | 89, 87% |
| 0.7 rad/s | 80% | 91% | 86% | 90.9% | 98% | 75 to 86% | 95, 94% |
| 0.5 rad/s | **89%** | **98%** | 91% | **93.7%** | 98 to 100% | 81 to 89% | 95, 95% |

It turned at 0.57 and 0.53 rad/s when told 0.5, and 0.73 when told 0.7. No falls.

**The website: `carry_arm_site_b`, `grab_site_b` grabbing, A and D only, 64 tries an item, the same grabs in every row.**
13 items (5 blocks, 4 pens, 4 pencils) are out of the claw before any key in every row; kept is of the 178 left.

| Turn while carrying | Block A, D | Pen A, D | Pencil A, D | Kept of 178 |
|---|---|---|---|---|
| 1.0 rad/s, as the website is now | 21, 23 of 32 | 23, 28 of 32 | 15 of 32, 24 of 31 | 134 |
| 0.7 rad/s | 26, 25 | 27, 27 | 25, 25 | 155 |
| 0.5 rad/s | 28, 29 | 28, 28 | 29, 25 | **167** |
| 1.0 rad/s, eased in over 0.17 s | 21, 23 | 24, 27 | 14, 24 | 133 |
| 0.5 rad/s, eased in | 28, 29 | 28, 28 | 29, 25 | 167 |

There, at 1.0 rad/s the losses after the key fall mostly after 4 s of turning (block 2, 2, 6, 5 in 0 to 1, 1 to 4, 4 to
7, 7 to 10 s; pencil 1, 5, 9, 5); at 0.5 rad/s few are left (block 0, 2, 0, 0; pencil 1, 0, 1, 3). Easing the turn in
changes nothing; the blocks seen falling at a turn's start (0083) do not show in this larger sample.

| Prediction | Result |
|---|---|
| T with the turns at 0.5 rad/s: both turns kept in 85% or more (55%). | **Right: 89 and 98%.** |
| T with the turns at 0.7 rad/s: both in 75% or more (45%). | Right: 80 and 91%. |
| Y, `carry_firm_fine_site_b`, `carry_match_site_a` | Training. |

**What this says.** Both simulators agree: how fast the robot turns is what loses the item, and at half the rate the
carry keeps 94% of what it holds at the key (here 93.7% over all commands). It is a setting of the website, not a
network: A and D at 0.5 rad/s while an item is held. The owner's to decide.

**How a stick leaves the claw (the website, A at 1.0 rad/s, 22 lost).** It slides straight down: it starts 7 mm right
of and 9 mm under the grip point and is lost 42 mm under it, 1 degree turned. Kept and lost sticks start in the same
place. On D the few lost ones leave forward, twisting (54 degrees at 0.7 rad/s). The claw is not even: the fixed jaw
is on the right, 11.5 mm from the grip point, the moving finger on the left; a stick sits against the fixed jaw.
The hold is light everywhere: 0.05 to 0.09 N m in the carries, of a claw that can give 1.18. The arm takes the
squeeze back in every run, and the website's stand-in with the full squeeze and no arm action lost the pencil in 24
of 29: squeezed hard between a fixed jaw and one finger, a thin stick is pushed out. So a firmer hold is not to be
had from the squeeze alone. What training can still try is where the stick sits: higher in the claw, so that there
is more finger under it to slide down. Not started.

## Changed 00:35 UTC 11 December, before either had started

`carry_firm_fine_site_b` and `carry_match_site_a` are not run: both train on `grab_site_a`'s holds, a grab the website
does not use, and 0084 shows a carry is only as good as its fit to the grab it follows. Their two predictions fall
away. The lanes go to 0086. Y runs on.

