# 0083 · The carry trained at 2 ms with the squeeze that works on the website; predictions

10 December 2026, 20:10 UTC. Instance 64350780. GPU hours of session 2026-12-b: 10.1 of 42.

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
