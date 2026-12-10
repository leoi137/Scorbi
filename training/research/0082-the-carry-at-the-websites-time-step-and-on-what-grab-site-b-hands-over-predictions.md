# 0082 · The carry at the website's time step, and on what `grab_site_b` hands over; predictions

10 December 2026, 19:45 UTC. Instance 64350780. GPU hours of session 2026-12-b: 9.7 of 42.

## Why

0081: with a light squeeze the website keeps a pencil through a carry in 22 of 30 tries and this simulator in 14 of
100. Two differences are known and not yet tried on the carry:

- **The time step.** The website steps 2 ms, training 5 ms. The items' contacts are set to a 6 ms time constant
  (`stiff_contacts`), which MuJoCo cannot hold at 5 ms steps: it uses twice the step, 10 ms (the website measured
  13 ms effective earlier). An 8 mm pencil between two fingers is where a softer contact shows first.
- **The grab.** The website carries what `grab_site_b` grabbed. Every carry here starts from `grab_site_a`'s holds.

## What is new

- Task `Scorbi-Carry-Net-Site-Light-Fine`: `Scorbi-Carry-Net-Site-Light` in 2 ms steps, 10 to a control step.
- Nothing else: `check_carry.py` already takes `--dt`, `check_grab.py --save_state` already writes held states.

## Runs

Lane 1, in this order:
1. `carry_light_site_a` tested again at `--dt 0.002` (`test_2ms.json`), and `carry_arm_site_b` (squeeze 0.11) the same.
2. `grab_site_b` tested with `--save_state`: its held states.
3. **Q. `carry_light_siteb_a`:** `Scorbi-Carry-Net-Site-Light` on `grab_site_b`'s held states, 1,500 updates, seed 1, 5 ms; its test.

Lane 2: **R. `carry_fine_site_a`:** `Scorbi-Carry-Net-Site-Light-Fine` on `grab_site_a`'s held states (written at 5 ms),
1,000 updates (each takes about twice as long), seed 1; its test at 2 ms. Tried for 5 updates first.

All with the frozen walk and 64 arm units a layer (0079).

| Prediction | How sure |
|---|---|
| `carry_light_site_a` at 2 ms: the pencil kept in 50% or more (at 5 ms: 14%). The step is the difference. | 50% |
| `carry_arm_site_b` (0.11) at 2 ms: the pencil kept in under 35% (the website: 5 of 29). | 60% |
| Both at 2 ms: 80% or more of the speed told on every command (the walk was trained at 5 ms and passes on the website). | 80% |
| Q: kept over all items within 8 points of M's 68% (whose grab it was matters little here). | 60% |
| R, tested at 2 ms: kept in 80% or more over all items. | 40% |
| R: the pencil kept in 60% or more. | 40% |

**What would count as wrong.** The pencil stays near 14% at 2 ms: the step is not it. Then what is left is the grab
(Q says) or the contact settings one by one (the finger takes the larger friction of the two on the website; feet 1.1).
The pencil is kept at 2 ms by networks trained at 5 ms: then training was never the problem, the test here was, and
the runs to send to the website are the ones already made.
