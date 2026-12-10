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
