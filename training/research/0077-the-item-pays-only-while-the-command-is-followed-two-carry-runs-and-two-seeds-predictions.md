# 0077 · The item pays only while the command is followed: two carry runs, and two seeds; predictions

10 December 2026, 13:46 UTC. Instance 64350780. GPU hours of session 2026-12-b: 3.7 of 42.

## Why

`carry_net_a` and `carry_site_a` keep their item in 95% of tries and do not move (0075). The item's two rewards
paid 3 a second to a robot standing still under any command.

## The one change: tasks `Scorbi-Carry-Gate` and `Scorbi-Carry-Gate-Site`

`item_kept` and `item_seated` are each multiplied by the walk's own tracking kernel, exp(-(linear error / 0.075)^2 -
(turn error / 0.6)^2). Told to stand, a kept and seated item pays 3 a second as before. Told 0.16 m/s and standing
still, it pays 1% of that. Everything else is 0075's: the kept walk made wider, the held states, the lift, the try
that ends when the item is lost.

## Runs, two lanes, each lane one script

- **F. `carry_gate_a`:** `Scorbi-Carry-Gate` on the held states of `grab_level_a`, 1,500 updates, seed 1. Then its test.
- **G. `carry_gate_site_a`:** `Scorbi-Carry-Gate-Site` on the held states of `grab_site_a`, the same. Then its test.
- After F: **`sit_b`**, 0076's run with seed 2, and its test. After G: **`carry_gate_site_b`**, G with seed 2, and its
  test (stopped at the next check-in if G parks or loses its items).

| Prediction | How sure |
|---|---|
| F and G do half or more of the speed told on forward 0.36 mph, backward, sideways and both turns (they do not park). | 70% |
| F: boxes kept for the 10 s in 80% of tries or more, over the eight commands. | 45% |
| G: kept in 70% or more over all items; the pen in 60% or more. | 35% |
| `sit_b`: every line of 0076's table at 95% or more. | 70% |

**What would count as wrong.** They park again: something else pays for standing (then the plan's fallback: the kept
walk untouched on the legs and a small policy for the arm). They walk and keep no more than the untrained 61%: 1,500
updates do not teach a hold that survives walking, and the hold has to be made at the grab (seated deeper, squeezed
harder) before the hand-over.

## Results (10 December 2026, 15:40 UTC; test: 1,024 tries from the held states, 10 s a command, update 1,500)

| | F `carry_gate_a` (boxes) | G `carry_gate_site_a` (boxes, block, pen, pencil) |
|---|---|---|
| Kept for the 10 s | 97.3% | 89.7% |
| Forward 0.16 m/s (0.36 mph) | 0.00 m/s | 0.086 m/s, kept 92% |
| Forward 0.31 m/s (0.7 mph) | 0.00 | 0.001 (stands), kept 94% |
| Backward 0.16 m/s | 0.00 | 0.123 m/s, kept 72% |
| Sideways 0.15 m/s | 0.00 | 0.076 m/s, kept 96% |
| Turn left / right 1 rad/s | 0.00 / 0.00 | 0.46 / 0.54 rad/s, kept 85% / 87% |
| Forward and turn | 0.00 | 0.082 m/s and 0.24 rad/s, kept 92% |
| Falls | 0 | 0 |
| Body over the floor | 54 mm | 62 mm |

G by item: pen 84 to 86%, pencil 91 to 95%, block 92 and 98%, boxes 72 to 98% (worst: the 20 mm box, 72%; the 50 g box, 81%).

| Prediction | Result |
|---|---|
| F and G do half or more of the speed told on forward 0.36 mph, backward, sideways and both turns (70%). | **Wrong.** F does not move at all. G does 46 to 77% of it and stands at 0.7 mph. |
| F: boxes kept in 80% or more (45%). | Right in number (97%), and empty: it stands still. |
| G: kept in 70% or more; the pen in 60% or more (35%). | **Right** (90%; pen 84 to 86%), at half the speed told. |
| `sit_b` | Cancelled before it started (0078). |

**What this says.** The gate takes the item's pay from a robot that stands, and F stands all the same: with the gate
its mean reward is negative, and it still prefers that to walking. What is left that pays for standing is the try
itself: a lost item ends it, and at update 0 walking loses 39% of the items in the first second. One network that has
to learn the hold and keep the walk gives up the walk first. So the plan's fallback (0079): the walk is not trained at
all. `carry_gate_site_b` (seed 2) was left to finish, as a second reading of G.

## `carry_gate_site_b` (G with seed 2), tested 17:25 UTC

Kept 78.3% (G: 89.7%), no falls. It walks more than G and keeps less: forward 0.137 of 0.16 m/s, 0.117 of 0.31 m/s,
backward 0.098, sideways 0.126 of 0.15, turns 0.82 and 0.61 of 1 rad/s. Kept in the left turn 50%, in the right 85%.
Block 94 and 97%, pen 61 to 70%, pencil 50 to 60%, boxes 73 to 98%. Two seeds of one setting, 12 points apart, and
neither does what it is told at 0.7 mph. The gate is not taken further.

