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
