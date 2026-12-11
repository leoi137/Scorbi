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

