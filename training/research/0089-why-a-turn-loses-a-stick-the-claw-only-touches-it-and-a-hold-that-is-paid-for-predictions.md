# 0089 · Why a turn loses a stick: the claw only touches it; and a hold that is paid for; predictions

11 December 2026, 04:00 UTC. Instance 64350780. GPU hours of session 2026-12-b: 17.9 of 42.

## What the website traced (about 03:50 UTC; `carry_arm_site_b`, `grab_site_b`, one pencil lost 8.86 s into a left turn)

- The pencil hangs between the fixed jaw and the finger, each touching it at two points about 20 mm apart. Each
  contact presses with 0.04 to 0.06 N, the pencil's own weight. **The claw motor gives 0.004 N m**: the carry holds
  the claw's target at -0.330 rad with the claw at -0.331. It barely squeezes.
- In a turn the pencil **creeps forward along its own length, about 1 mm for each radian turned**, to either side:
  6 to 15 mm ahead of the grip point in 8.5 s of A, 2 to 13 mm in 10 s of D, 6 to 10 mm in 10 s at half the rate
  (14 mm in 20 s). Walking forward: 7 to 8 mm in 10 s. Standing: none. Past the jaws' front contacts (12 to 14 mm)
  it tips forward and drops. No leg, no floor, nothing else touches it; the body stays within 2 degrees of level.
- So a stick outlasts a turn if it starts far enough back for the angle turned. And **0085's reading was half a
  test's doing**: at half the rate a 10 s test turns half the angle. `carry_arm_site_b` at 0.5 rad/s for 20 s keeps 148
  of 178 (10 s: 167; 1.0 rad/s for 10 s: 134). Turning slower saves a third of the turn's losses for the same angle,
  not three quarters.

This is what 0088 could not see in the root's pose: it is not shake, it is a slide in a hold with no force in it.

## Why the hold has no force in it (read from the rewards)

`claw_over` costs 10 x (torque - 0.36)^2 a second over the servo's rated 0.36 N m. The hand-over's squeeze of 0.11 rad
asks 0.8 to 1 N m, which costs 2 to 4 a second, so the arm takes it back. **Nothing pays for a squeeze under the
rated torque**, so it takes all of it back: a kept item pays the same held with 0.3 N m or with none. 0088's "a stick
is held by the claw's shape, not by its force" was right as a description and wrong as a limit: nobody asked for
force. (The website's stand-in lost pencils at the full squeeze; whether a squeeze of 0.2 or 0.3 N m pushes a stick
out is what these runs find out.)

## What is new

- `claw_firm`: while the item is kept, 1.5 a second times the claw's closing torque as a share of a hold torque.
- Tasks `Scorbi-Carry-Net-Site-Match-Firm` (0.18 N m, half the rated torque) and `-Firmer` (0.30 N m). Nothing else
  differs from X's task (0084).

## Runs: the frozen walk, 64 arm units, the held states of `grab_site_b`, 2 ms, 1,000 updates, seed 1

- **FA. `carry_firm18_siteb_a`** and **FB. `carry_firm30_siteb_a`**. Each tested for 10 s and, since the creep goes with
  the angle turned, for 20 s (`test_20s.json`).
- On a third lane: `carry_arm_site_b` and X `carry_match_siteb_a` tested for 20 s in the same world, to compare with.

| Prediction | How sure |
|---|---|
| FA's claw torque in its test: 0.12 N m or more (the reward is taken). | 70% |
| X and `carry_arm_site_b` at 20 s: both turns kept under 70% (the creep shows here too). | 60% |
| FA at 20 s: both turns kept 15 points or more above X's. | 45% |
| FA at 10 s: kept over all items 90% or more (X: 87.1%). | 40% |
| FB keeps the pencil worse than FA (a hard squeeze pushes a thin stick out). | 45% |
| The better of the two on the website: A and D 38 of 48 or more (now 32); more than 167 of 191. | 40% |

**What would count as wrong.** The torque stays low with the reward on: a firmer squeeze loses the item often
enough to cost more than it pays, and it is the claw's shape after all. The torque rises and the turns lose as many:
the creep does not care about the force, and what is left is where the stick sits at the hand-over (nearer its
middle, further back), which is the grab's.

## Added 04:05 UTC: the website's line to compare the firm carries with, and its correction

`carry_arm_site_b`, `grab_site_b`, A at 1.0 rad/s for 20 s: the claw motor gives 0.0062 to 0.0063 N m on average while
it holds, and the pencil creeps 1.0 to 1.3 mm for each radian turned. Try 10: lost after 9.9 rad, crept 13.1 mm
(5.7 to 18.9 mm ahead of the grip point). Try 42: kept for 22.3 rad, crept 22.7 mm (2.0 to 24.7 mm).
**Corrected by the website:** there is no fixed point past which a pencil tips out (try 42 held at 24.7 mm), so
"a stick outlasts a turn if it starts far enough back" above does not hold. The creep and the hold without force stand.
The website will run the 20 s A and D lines and this trace on the same tries for FA and FB.

Both new tasks trained for 5 updates before the runs (`claw_firm` read 0.07 and 0.04). FA and FB started 03:59 UTC.


## Results, 11 December 05:45 UTC

FA finished. **FB did not train**: with five processes on the GPU at 03:59 UTC it ran out of GPU memory at its first
update, and the queue then tested its `model_0.pt`, the walk with an untrained arm. That folder and its logs are
renamed `..._carry_firm30_siteb_a_oom`; its two test files say nothing about the recipe. FB was started again alone
at 05:39 UTC (`q_firm17.sh`, which tests only a run that has its last checkpoint). The GPU sat idle from 04:53 to
05:39 UTC.

Site-Match world, held states of `grab_site_b`, 1,024 tries a test, kept in % of tries:

| Carry | Test | Kept | Claw N m | Turn left / right | Forward and turn | Other five commands | Blocks | 140 mm sticks | 120 mm sticks |
|---|---|---|---|---|---|---|---|---|---|
| `carry_arm_site_b` | 10 s | 88.9 | 0.069 | 80 / 86 | 80 | 92.9 | 87.8 | 99.5 | 82.3 |
| | 20 s | 74.2 | 0.064 | 41 / 53 | 59 | 88.4 | 70.9 | 95.7 | 63.7 |
| X `carry_match_siteb_a` | 10 s | 87.1 | 0.089 | 77 / 69 | 84 | 93.1 | 86.8 | 96.4 | 78.6 |
| | 20 s | 70.4 | 0.082 | 36 / 25 | 61 | 88.6 | 69.0 | 82.7 | 63.0 |
| FA `carry_firm18_siteb_a` | 10 s | 89.5 | 0.111 | 78 / 82 | 80 | 95.2 | 89.6 | 98.3 | 80.3 |
| | 20 s | 72.6 | 0.102 | 32 / 45 | 55 | 90.0 | 70.7 | 92.3 | 59.3 |

| Prediction | How sure | Result |
|---|---|---|
| FA's claw torque 0.12 N m or more. | 70% | **Missed, narrowly.** 0.111 at 10 s, 0.102 at 20 s: a quarter over X, 60% over `carry_arm_site_b`, and well short of the 0.18 paid for. |
| X and `carry_arm_site_b` at 20 s: both turns under 70%. | 60% | **Right.** 36 / 25 and 41 / 53. |
| FA at 20 s: both turns 15 points or more above X's. | 45% | **Wrong.** Left 4 under, right 20 over; against `carry_arm_site_b` both are 8 to 9 under. |
| FA at 10 s: 90% or more. | 40% | **Missed, narrowly.** 89.5%. |
| FB keeps the pencil worse than FA. | 45% | Not known yet: FB runs again. |
| The better of the two on the website: 38 of 48 turns, more than 167 of 191. | 40% | Not sent: FA does not beat `carry_arm_site_b` here. |

- **Paying for 0.18 N m buys a little torque and no turns.** FA ties `carry_arm_site_b` and X at 10 s and at 20 s.
- **Twenty seconds of turning loses blocks as often as sticks.** From 10 s to 20 s the blocks fall from 87 to 90% kept
  to 69 to 71%, the 120 mm sticks from 79 to 82% to 59 to 64%; the 140 mm sticks hold best. The website's trace was
  of a pencil; whatever works an item out in a turn works on a block too.
- The other five commands lose little more in 20 s than in 10 s (88 to 90% against 93 to 95%). The turn is the gap.
- Seen in passing, in the test of FB's untrained start (the arm is noise, so it is no measure of a squeeze): the claw
  stayed at the hand-over's 0.2 N m, blocks were kept 85% at 10 s, sticks 0 to 9%.

FB decides between this note's two "wrong"s. Next to it runs a carry that is paid for the item not creeping (0090).

## FB's result, 11 December 07:40 UTC

`2026-12-11_05-39-22_carry_firm30_siteb_a` (the second start; 1,000 updates), same tests:

| Carry | Test | Kept | Claw N m | Turn left / right | Forward and turn | Other five commands | Blocks | 140 mm sticks | 120 mm sticks |
|---|---|---|---|---|---|---|---|---|---|
| FB `carry_firm30_siteb_a` | 10 s | 90.2 | 0.125 | 72 / 88 | 87 | 95.0 | 90.1 | 97.4 | 83.3 |
| | 20 s | 73.8 | 0.116 | 31 / 50 | 64 | 89.0 | 70.5 | 91.7 | 66.7 |

| Prediction | How sure | Result |
|---|---|---|
| FB keeps the pencil worse than FA. | 45% | **Wrong.** Its sticks are kept as well or better (120 mm: 83.3 and 66.7% against FA's 80.3 and 59.3%). |
| The better of the two on the website: 38 of 48 turns, more than 167 of 191. | 40% | **Not sent.** Neither beats `carry_arm_site_b` in this world, so there is nothing for the website to find. |

- **Paid for 0.30 N m the arm holds with 0.12**, as it does paid for 0.18 (0.10 to 0.11). It will not squeeze harder
  than that for 1.5 a second; a harder squeeze must lose items often enough to cost more.
- **At 20 s the four carries keep 72.6 to 74.2% and lose the turns alike** (left 31 to 41%, right 25 to 53%). This is
  the first of the two "wrong"s, and near enough the second: the torque barely rose, and what rose bought nothing.
- At 10 s FB reaches 90.2% over all items, the first carry over 90 in this world, by 1.3 points on a test whose
  seeds differ by more. Not a result.
