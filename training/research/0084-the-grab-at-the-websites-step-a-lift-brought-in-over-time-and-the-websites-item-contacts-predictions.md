# 0084 · The grab at the website's step, a lift brought in over time, and the website's item contacts; predictions

10 December 2026, 21:45 UTC. Instance 64350780. GPU hours of session 2026-12-b: 11.7 of 42.

R, S and T (0082, 0083) are still training (R at update 943 of 1,000; S and T at 688), none tested. Their lanes empty
before the next check-in, so what follows them is decided now, from the website's test of `carry_arm_site_b` (0082),
and does not depend on how they come out.

## Why: where the website still loses items (64 tries an item, `carry_arm_site_b`)

- 4 blocks of 63 are out of the claw before any key: the grab's. Both grabs were trained at 5 ms steps, with the
  items' contacts at 0.01 s where the website has 0.006 s.
- 7 sticks of 128 are dropped standing still in the first 1.2 s, while the arm lifts 0.4 rad. The lift is a step in
  the target, slowed only by the low-pass and the 3 rad/s limit: 0.13 s.
- The rest in the turns.

Fixing the first would take the block from 53 to 57 of 63 (90%); the second, the pencil from 54 to 59 of 64 (92%).

## What is new

- `Scorbi-Grab-Site-Fine`: `Scorbi-Grab-Site` in 2 ms steps, the items' contacts at 0.006 s.
- `Scorbi-Carry-Net-Site-Fine-Ease`: 0083's task with the lift brought in over 0.6 s, in a line (`ArmEaseAction`). The
  squeeze is there from the first step. The website would have to do the same; the rule is in the class.
- `Scorbi-Carry-Net-Site-Match`: 0083's task with the items' contacts at 0.006 s.
- `check_carry.py` writes `lift_seconds`.

## Runs, each on the lane a run of 0082 or 0083 leaves; none could be tried first (the GPU's memory is full)

The first lane to empty tries each new task for 5 updates, and a task that does not train is replaced by a further
seed of 0083's S or T.

- **U. `grab_site_fine_a`:** `Scorbi-Grab-Site-Fine`, 1,000 updates from `grab_site_b` at 1,500, noise 0.2, seed 1; its
  test in its own world; then its held states.
- **V. `carry_ease_siteb_a`:** `Scorbi-Carry-Net-Site-Fine-Ease`, held states of `grab_site_b`, 1,000 updates, seed 1;
  tested at 2 ms. Against S: the lift.
- **X. `carry_match_siteb_a`:** `Scorbi-Carry-Net-Site-Match`, the same states; tested at 2 ms. Against S: the contacts.

| Prediction | How sure |
|---|---|
| U: held at the end of the grab test in 95% or more for the block, the pen and the pencil. | 65% |
| U on the website: 2 or fewer blocks of 63 out of the claw before any key (now 4). | 40% |
| V: kept through the hand-over in 98% or more (S and the others: 95 to 96%). | 50% |
| V: kept over all items 2 points or more above S. | 45% |
| X: kept over all items above S; the pencil above S. | 50% |
| V and X: 80% or more of the speed told on every command. | 90% |

**What would count as wrong.** V loses as many in the hand-over as S: it is not the lift that drops them but the
legs coming down 20 mm, or the squeeze arriving at once. U holds fewer than `grab_site_b` did at 5 ms: a grab learnt
on soft contacts does not carry over to stiff ones in 1,000 updates, and the grab needs a full run at 2 ms.

## U `grab_site_fine_a`, tested 00:00 UTC 11 December (1,024 tries in its own world: 2 ms steps, item contacts 0.006 s; update 1,000)

Picked up 100%, held 2 s 100%, held to the end 99.8%, dropped at some time 1.8%, no falls (`grab_site_b` in its 5 ms
world: 100%, 100%, 99.7%, 1.9%). Block, pen and pencil: held 2 s in 100%, dropped in 0 to 1.6%.
**It holds about twice as hard:** claw torque on the pencil 0.031 N m (`grab_site_b`: 0.014), the pen 0.05 (0.028), the
block 0.11 (0.068), the 50 g box 0.39 (0.32).

| Prediction | Result |
|---|---|
| U: held at the end in 95% or more for the block, the pen and the pencil (65%). | Right: 99.8% over all items; those three dropped in 0 to 1.6% of tries. |
| U on the website: 2 or fewer blocks of 63 out of the claw before any key (40%). | Asked of the website. |

Its held states are written (`grab_site_fine_a.state.npz`) and Y (0085) trains on them. V and X: not tested yet.

## The website's test of U `grab_site_fine_a` with `carry_arm_site_b` as the carry (about 00:25 UTC 11 December)

64 tries an item, 8 a key, the seeds of `grab_site_b`'s runs.

- **Grabs:** block 64 of 64, pen 64, pencil 63; no falls; 4.5 s to a hold (`grab_site_b`: 63, 64, 64).
- **Out of the claw before any key: block 2, pen 4, pencil 40** (`grab_site_b`: 4, 2, 5).
- Kept, all keys, at 1.0 rad/s: 125 of 191 (`grab_site_b`: 167). At 0.5 rad/s: 140; every pencil still in the claw at
  the key was kept.

| Prediction | Result |
|---|---|
| U on the website: 2 or fewer blocks of 63 out of the claw before any key (40%). | Right: 2. And 40 pencils, which was not foreseen. |

**Why the pencils.** U ends its grab with the elbow at -1.43 rad on every item; `grab_site_b` at -1.05 on the sticks
and -1.25 on the block; `grab_site_a`, whose holds `carry_arm_site_b` trained on, at -0.95 and -1.06 (read from the
three files of held states; the website read -1.42 and -1.05). `carry_arm_site_b` drives the arm to one place from any
start (shoulder 0.65, elbow at its limit -1.92): from U's pose the forearm tips 0.25 rad up in 0.3 s and the pencil
is on the floor. Kept and lost pencils hand over in the same pose. It is the carry off the starts it trained on, as
0083 showed the other way round (trained on `grab_site_b`'s holds: 1 stick dropped in the lift, not 5 or 7).
**A grab and its carry are a pair.** `grab_site_b` with `carry_arm_site_b` stays the website's pair. 0086.

## V and X, tested about 00:50 UTC 11 December (each at 2 ms in its own world, 1,021 tries from the held states of `grab_site_b`, update 1,000)

| | S `carry_firm_fine_siteb_a` (0083) | V `carry_ease_siteb_a` (lift over 0.6 s) | X `carry_match_siteb_a` (item contacts 0.006 s) |
|---|---|---|---|
| Kept for the 10 s, all | 78.3% | 72.1% | **87.1%** |
| Kept through the hand-over | 97.7% | 96.0% | 98.1% |
| Block | 91, 81% | 83, 77% | 94, 89% |
| Pen | 91 to 94% | 72 to 78% | 94 to 98% |
| Pencil | 50 to 59% | 50 to 56% | **77 to 81%** |
| Turn left / right | 51 / 62% | 34 / 42% | 77 / 69% |
| The five commands without a turn | 78 to 98% | 78 to 96% | 87 to 97% |
| Claw torque | 0.064 N m | 0.043 | 0.089 |

No falls; 88 to 103% of the speed told.

| Prediction | Result |
|---|---|
| V: kept through the hand-over in 98% or more (50%). | **Wrong: 96.0%**, under S. |
| V: kept over all items 2 points or more above S (45%). | **Wrong: 6 points under.** |
| X: kept over all items above S; the pencil above S (50%). | **Right: 87.1% against 78.3%; the pencil 77 to 81% against 50 to 59%.** |
| V and X: 80% or more of the speed told (90%). | Right. |

**What this says.** The lift brought in over time does not help and is dropped (one seed; but it is worse on every
line, the website would have to build it, and S already drops only 1 stick in the lift there). X is the best carry
tested here. Its test world differs from S's (the items' contacts), so how much is the network and how much the
world is not yet known: 0087 tests S in X's world. X goes to the website with `grab_site_b`, whose holds it trained on.

