# 0083 · The carry trained at 2 ms with the squeeze that works on the website; predictions

10 December 2026, 20:00 UTC. Instance 64350780. GPU hours of session 2026-12-b: 9.9 of 42.

## Why

0082: every carry so far was trained at 5 ms steps, where a stick's hold is not the website's. Tested at 2 ms,
`carry_arm_site_b` (squeeze 0.11) keeps 81% here and 167 of 191 on the website. None was trained at 2 ms with 0.11.

## What is new

Task `Scorbi-Carry-Net-Site-Fine`: `Scorbi-Carry-Net-Site` (squeeze 0.11) in 2 ms steps. The frozen walk and 64 arm
units a layer, as 0079.

## Runs, beside R (`carry_fine_site_a`: squeeze 0.02, 2 ms, the held states of `grab_site_a`)

- **S. `carry_firm_fine_siteb_a`:** on the held states of `grab_site_b`, the grab the website uses. 1,000 updates,
  seed 1. Tested at 2 ms on the same states.
- **T. `carry_firm_fine_site_a`:** the same on the held states of `grab_site_a`. Tested at 2 ms.

T against R is the squeeze, trained at the right step. S against T is whose grab it was. T against
`carry_arm_site_b` at 2 ms (81.3%) is what training at 2 ms adds. Three runs at once, about 9 s an update.

| Prediction | How sure |
|---|---|
| T, tested at 2 ms: kept over all items more than the 81.3% of `carry_arm_site_b`. | 60% |
| T: the pencil kept in 70% or more (`carry_arm_site_b` at 2 ms: 48 to 60%). | 40% |
| S: kept in 85% or more over all items. | 45% |
| R (0.02) keeps the pencil worse than T (0.11). | 65% |
| S on the website: more than the 167 of 191 of `carry_arm_site_b`. | 50% |
| Both turns stay the worst commands in S and T, under 80%. | 70% |

**What would count as wrong.** T keeps no more than 81%: the step matters to the test, not to what the arm learns,
and what is left (the turns; the sticks dropped while the arm lifts) needs something else: a slower lift, or a grab
that seats deeper. R keeps the pencil as well as T: trained at the right step the arm finds its own squeeze, and
the number at the hand-over does not matter.

## Results (23:40 UTC; each tested at 2 ms on the held states it trained on, about 1,020 tries, update 1,000)

| | R `carry_fine_site_a` (0.02, a's holds) | T `carry_firm_fine_site_a` (0.11, a's holds) | S `carry_firm_fine_siteb_a` (0.11, b's holds) | `carry_arm_site_b` at 2 ms (0.11, trained at 5 ms; 0082) |
|---|---|---|---|---|
| Kept for the 10 s, all | 76.2% | **82.6%** | 78.3% | 81.3% |
| Block | 88, 83% | 89, 87% | 91, 81% | 87, 88% |
| Pen | 91 to 94% | 91 to 92% | 91 to 94% | 97 to 100% |
| Pencil | 38 to 41% | 61 to 71% | 50 to 59% | 48 to 60% |
| Turn left / right | 50 / 55% | 51 / 73% | 51 / 62% | 63 / 70% |
| Forward and turn | 70% | 69% | 69% | 72% |
| The five commands without a turn | 71 to 95% | **90 to 98%** | 78 to 98% | 74 to 96% |
| Kept through the hand-over | 96.9% | 96.8% | 97.7% | 96.1% |
| Speed, of what is told | 89 to 103% | 90 to 103% | 92 to 102% | 91 to 103% |

No falls in any.

| Prediction | Result |
|---|---|
| T: kept more than the 81.3% of `carry_arm_site_b` (60%). | Right by 1.3 points, which is inside what two seeds differ by (0081). |
| T: the pencil in 70% or more (40%). | Wrong: 61 to 71%. |
| S: kept in 85% or more (45%). | Wrong: 78.3%. |
| R (0.02) keeps the pencil worse than T (0.11) (65%). | **Right: 38 to 41% against 61 to 71%.** The squeeze matters when trained at the right step too. |
| Both turns stay the worst commands, under 80% (70%). | **Right: 51 to 73%.** |
| S on the website: more than 167 of 191 (50%). | Asked of the website (S and T). |

0082's two on R: kept in 80% or more (40%): wrong, 76.2%. The pencil in 60% or more (40%): wrong, 38 to 41%.

**What this says.** Training at 2 ms adds little to a network trained at 5 ms and tested at 2 ms: the step mattered
to the test. The squeeze is settled: 0.11. **What is left is the turns.** T keeps 90 to 98% on every command without
a turn and 51 to 73% in a turn; on the website A and D keep 32 of 48 and the other six keys 135 of 143. The arm has
no joint that turns about the upright axis, so it cannot undo what a turn does to the item; it can only hold harder
or the robot can turn slower. 0085.

Also read from the held states: the claw's range ends at -0.436 rad. On the pencil the claw is at -0.347 rad, on the
pen at -0.324: the target can go 0.09 and 0.11 rad further shut and no more, so 0.11 is as much squeeze as the
range gives a pencil (0.8 N m asked).

