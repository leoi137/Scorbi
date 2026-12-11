# 0096 · The carry on the walk that rests on four feet, and three times the cost on uneven feet; predictions

11 December 2026, 13:40 UTC. Instance 64350780. GPU hours of session 2026-12-b: 27.6 of 42.

## Why

- 0090 left the turn's losses to "the walk itself" among other things, and said the next carry is trained on the next
  walk. W4 (`rough_rest2_rare_a` at 1,500) is the next walk, if the website's test agrees. A carry has its walk frozen
  inside, so W4 needs its own.
- 0095: `uneven_feet` at 2 a second evens the feet at 0.12 m/s by a third and stops there. The owner's "not fluid"
  is still open. One run with three times the cost, to see whether the slow walk can be had and at what price.

## Runs

- **C. `carry_match_w4_a`**: X's task (`Scorbi-Carry-Net-Site-Match`, 0084) and settings, W4 frozen inside, 64 arm
  units, the held states of `grab_site_b`, 2 ms, 1,000 updates, seed 1. Tested 10 s and 20 s as 0089.
- **W8. `rough_rest2_rare_even3_a`**: from W4 at 1,500, task `Scorbi-Velocity-Rough-Rest2-Rare-Even3` (the cost on
  uneven feet 6 a second), 1,500 updates, flat test at 500, 1,000 and 1,500.

Both trained 5 updates with 512 robots.

| Prediction | How sure |
|---|---|
| C at 10 s keeps within 3 points of X's 87.1%, no falls. | 65% |
| C at 20 s: both turns kept no better than 5 points over `carry_arm_site_b`'s 41 / 53. | 65% |
| W8 at some tested point: shares at 0.06 m/s within 0.20 and at 0.12 m/s within 0.12. | 35% |
| W8 at that point passes the whole flat test. | 25% |
| W8 at 1,500 falls more on the house ground than W6's 1,072. | 60% |
| W8 keeps the four-footed rest at every point. | 75% |

**What would count as wrong.** C far under X: the held states were made with the kept walk's rest (three feet, 62
mm), and a walk that stands differently drops what it is handed; then the grab's hand-over is to be made on W4 too.
W8 even and whole: then the first cost was only too small, and W8 is the walk to offer instead of W4.

## Results, 11 December 15:40 UTC

C `2026-12-11_13-40-37_carry_match_w4_a` (W4 frozen inside), same tests as 0089; X and `carry_arm_site_b` have the
live walk inside:

| Carry | Test | Kept | Claw N m | Turn left / right | Forward and turn | Other five commands | Blocks | 140 mm sticks | 120 mm sticks |
|---|---|---|---|---|---|---|---|---|---|
| C `carry_match_w4_a` | 10 s | 86.9 | 0.067 | 78 / 59 | 84 | 94.8 | 84.0 | 96.9 | 86.5 |
| | 20 s | 69.9 | 0.061 | 37 / 8 | 64 | 90.1 | 64.8 | 81.8 | 75.0 |
| X `carry_match_siteb_a` | 10 s / 20 s | 87.1 / 70.4 | 0.089 / 0.082 | 77 / 69, 36 / 25 | 84 / 61 | 93.1 / 88.6 | | | |

W8 `2026-12-11_13-40-38_rough_rest2_rare_even3_a` at 500 / 1,000 / 1,500: flat test 702 / 704 / 679 of 736 (backward
0.7 mph and more off course); the feet's shares apart at 0.06 m/s 0.42 / 0.46 / 0.29 and at 0.12 m/s 0.25 / 0.26 /
0.14; rests on four feet at every point; house ground at 1,500: **1,776 falls** of 4,096 (W6 1,072, W4 846).

| Prediction | How sure | Result |
|---|---|---|
| C at 10 s within 3 points of X's 87.1%, no falls. | 65% | **Right.** 86.9%. |
| C at 20 s: turns no better than 5 points over 41 / 53. | 65% | **Right.** 37 / 8: the right turn keeps 8%. |
| W8 at some point: shares within 0.20 at 0.06 m/s and 0.12 at 0.12 m/s. | 35% | **Wrong.** Nearest at 1,500: 0.29 and 0.14. |
| W8 there passes the whole flat test. | 25% | **Wrong.** 679. |
| W8 at 1,500 falls more on the house ground than 1,072. | 60% | **Right.** 1,776. |
| W8 keeps the four-footed rest. | 75% | **Right.** |

- **Another walk under it changes nothing in the carry**: 86.9 and 69.9% against X's 87.1 and 70.4%. The turns lose
  the same share, to the other side. The walk is not where the turn's losses come from.
- **Three times the cost on uneven feet buys a little evenness and takes the walk apart on rough ground** (falls
  doubled). `uneven_feet` is not the way to a fluid walk; closed.
