# 0079 · The carry with the walk not trained: the arm gets units of its own; predictions

10 December 2026, 15:50 UTC. Instance 64350780. GPU hours of session 2026-12-b: 5.8 of 42.

## Why

Two tries at one network that learns to hold while it walks (0075, 0077) ended standing still or at half speed. The
kept walk (`rough_keep_plain_a`, update 4,000) passes every key on the website. So it is no longer trained.

## What is new (`train.py`, `agent_cfg.py`; no new task)

- `SCORBI_ARM_UNITS=64`: the policy's hidden layers are 320, 192 and 128 wide in place of 256, 128 and 64. The saved
  walk fills the first 256, 128 and 64 units and its 12 actions, as before.
- Those rows get **no gradient**, in every layer, and they read nothing from the new units or the four new inputs.
  The legs are the saved walk, to the bit, whatever the arm learns. Their action noise is fixed at 0.05; the input
  normaliser is frozen.
- The 64 new units of each layer start with fresh weights and read everything (the 55 inputs, the walk's units). The
  three arm actions read the walk's last 64 units and the new 64. Only these learn. It is still one network of 55
  inputs and 15 outputs for the website; a test needs `SCORBI_ARM_UNITS=64` to build it.
- Tasks: `Scorbi-Carry-Net` and `Scorbi-Carry-Net-Site` (0075), without the gate: a network that cannot stop the legs
  needs no pay for walking. Arm noise 0.2 at the start.

## Runs

- **J. `carry_arm_site_a`:** `Scorbi-Carry-Net-Site`, held states of `grab_site_a`, 1,500 updates, seed 1. A third
  lane, started now beside `carry_gate_site_b` and `sit_site_a`. Then its test, then **`carry_arm_site_b`**, seed 2.
- **K. `carry_arm_a`:** `Scorbi-Carry-Net`, the eight boxes, held states of `grab_level_a`, after lane 2 ends.

At update 0 this is 0075's untrained reading: it walks as told and 61% of the items outlast the first second.

| Prediction | How sure |
|---|---|
| J and K do 80% or more of the speed told on every command (the legs are the walk; the item is light). | 85% |
| J: kept for the 10 s in 70% or more over all items. | 60% |
| J: kept in 85% or more, and the pen in 80% or more. | 35% |
| K: boxes kept in 85% or more. | 40% |
| The losses that remain are in the first second after the hand-over (the walk drops the body 20 to 30 mm at once), not in the walking. | 60% |

**What would count as wrong.** The walk's speed falls under 80% with frozen legs: the item or the raised arm upsets
the walk, and the walk needs a touch-up with an arm held out. Kept stays near 61%: an arm cannot save what the legs'
first jolt throws out; then the hand-over itself has to be eased (leg targets blended from the grab's stance to the
walk's over half a second, which the website can do as well).

## Results: J `carry_arm_site_a` (17:26 UTC; 1,019 tries from the held states of `grab_site_a`, 10 s a command, update 1,500)

| Command | Did | Kept for the 10 s |
|---|---|---|
| Stand | still | 92% |
| Forward 0.16 m/s (0.36 mph) | 0.154 m/s | 70% |
| Forward 0.31 m/s (0.7 mph) | 0.281 m/s | 59% |
| Backward 0.16 m/s | 0.162 m/s | 73% |
| Sideways 0.15 m/s | 0.147 m/s | 85% |
| Turn left / right 1 rad/s | 1.03 / 1.04 rad/s | 56% / 54% |
| Forward 0.16 m/s and turn 0.8 rad/s | 0.150 m/s and 0.81 rad/s | 68% |
| **All** | | **69.7%**, no falls |

By item: block 94 and 95%; the eight boxes 81 to 95%; **pen 48 to 61%; pencil 14 to 25%**. By how far the item's
middle was from the grip point at the hand-over: 0 to 9 mm 93 to 94% kept; 9 to 12 mm 79%; 12 to 16 mm 57%; over 16 mm
40%. Kept through the hand-over itself: 96%. A lost item is lost after 4.7 s on average. Claw torque 0.07 N m: the arm
has taken most of the 0.11 rad squeeze back.

| Prediction | Result |
|---|---|
| J does 80% or more of the speed told on every command (85%). | **Right:** 91 to 104%. This is the first carry here that walks as it is told. |
| J: kept in 70% or more over all items (60%). | Wrong by a hair: 69.7%. |
| J: kept in 85% or more, the pen in 80% or more (35%). | Wrong: the pen 48 to 61%. |
| The losses that remain are in the first second after the hand-over (60%). | **Wrong.** 96% outlast the hand-over; the losses come seconds into the walking, most in the turns. |
| K | Not run yet (moved behind 0081's M). |

**What this says.** The legs are settled: frozen, they walk as the kept walk does with an item in the claw. What is
left is the sticks, and an item that was not seated at the grip point when the grab ended. The website's stand-in with
the same squeeze kept the pen in 15 of 29 and the pencil in 5 of 29: the two simulators agree here. A recording of a
lost pencil (try 55, forward and turn) shows it working down out of the claw over seconds, not thrown. So the next
step is at the grab, not at the hand-over's first second: a stick held nearer its middle and deeper in the claw
(decided after M's test, 0081). Leg-target blending is dropped: the hand-over loses 4%.

## K `carry_arm_a` (boxes, held states of `grab_level_a`), tested about 19:50 UTC

Kept 83.1% of 1,020, no falls, 88 to 103% of the speed told. By box: 62 and 64% (16 and 20 mm), 75% (30 x 30 x 18 mm,
30 g), 91 to 96% the rest. Turns 69 and 63%; the other commands 78 to 96%.
Prediction "K: boxes kept in 85% or more" (40%): wrong by 2 points. "80% or more of the speed" (85%): right.

