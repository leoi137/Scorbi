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

## Results (20:00 UTC)

**The same two networks, tested here at 5 ms and at 2 ms** (1,019 tries, held states of `grab_site_a`):

| | `carry_light_site_a` (0.02) 5 ms | 2 ms | `carry_arm_site_b` (0.11) 5 ms | 2 ms |
|---|---|---|---|---|
| Kept, all items | 68.1% | 73.7% | 69.5% | **81.3%** |
| Pen | 66 to 67% | 81 to 83% | 55 to 67% | **97 to 100%** |
| Pencil | 14% | 28 to 37% | 16 to 23% | 48 to 60% |
| Block | 87, 88% | 87, 88% | 92, 92% | 87, 88% |
| Both turns | 50, 45% | 54, 49% | 50, 52% | 63, 70% |
| Speed, of what is told | 89 to 104% | 89 to 103% | 91 to 103% | 91 to 103% |

**The website's own test of the same two** (64 tries an item, `grab_site_b` grabbing, no glue, 8 tries a key):

| | Block | Pen | Pencil | All | A and D only |
|---|---|---|---|---|---|
| `carry_light_site_a` (0.02) | 51 of 63 | 55 of 64 | 13 of 64 | 119 of 191 | 25 of 48 |
| `carry_arm_site_b` (0.11) | 53 of 63 | 60 of 64 | 54 of 64 | **167 of 191** | 32 of 48 |
| The website's scripted carry | 52 of 63 | 58 of 64 | 51 of 64 | 161 of 191 | 27 of 48 |

There: 4 blocks are out of the claw before any key (the grab's loss, the same 4 tries in all three); the network drops
7 sticks standing still in the first 1.2 s, while its arm lifts 0.4 rad (the script drops none there); after the key
the losses are in the turns (A and D 32 of 48, the other six keys 135 of 143).

| Prediction | Result |
|---|---|
| `carry_light_site_a` at 2 ms: the pencil in 50% or more (50%). | Wrong in number (28 to 37%), right in direction: twice the 14%. |
| `carry_arm_site_b` at 2 ms: the pencil under 35% (60%). | **Wrong: 48 to 60%**, and the pen 97 to 100%. |
| Both at 2 ms: 80% or more of the speed told (80%). | Right. |
| Q | Stopped at update 143 (below). |

**What this says.**

- **The 5 ms step was most of the disagreement.** At 2 ms this simulator ranks the two squeezes as the website does
  (0.11 keeps the sticks, 0.02 does not) and keeps the pen. 0081's "the squeeze changes nothing" was true only at
  5 ms. The website's earlier stand-in (no arm action) pointed the other way and does not hold for trained networks.
- **A carry network is now the best carry on the website**: `carry_arm_site_b`, 167 of 191 against the script's 161,
  trained at the wrong step. Not yet 90% on the block or the pencil.
- The pencil is still 48 to 60% here against 84% there: the grab (`grab_site_a` here, `grab_site_b` there), or the
  test (10 s here, turns at 1 rad/s). Not settled.
- **Q `carry_light_siteb_a` was stopped at update 143**: it trained at 5 ms with the light squeeze, both now shown
  wrong for the sticks. The held states of `grab_site_b` were written and are used in 0083. R runs on (light, 2 ms).
- `train.py` wrote only the 12 leg joints as a carry network's `action_joints` (the website found it). Now every
  action term's joints, in output order, and `action_terms`.

