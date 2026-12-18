# 0116 · The blind grab and round items: batteries, a crayon, balls; predictions

18 December 2026, 11:00 UTC. Instance 64350780, session 2026-12-d. Written while 0115's first wave runs and before
any run or test below; queued to start when 0115's lane A ends, so that the GPU is not idle. Results go in a
results note.

## Why

Every blind grab was trained and tested on sixteen boxes: eight cubes and blocks, the website's toy block, a pen and
a pencil as square sticks. The owner asked for clips of household items and there are no round ones to show. In
session 2026-12-a a grab trained on the round items learned them and then held boxes in half its tries (the footage
page's story 10): Newton's solver wants the same kind of shape in every world, so boxes and capsules cannot share a
run.

## What is new

- `Scorbi-Grab-Round-Blind-Reach` and `-Real`: the blind reach tasks with `ROUND`'s eight capsules (a ping-pong
  ball, a bouncy ball, a marble, an AA and an AAA battery, the end of a glue stick, a lip balm, a crayon), with the
  twist and stiff contacts of the website's items.

## Tests and runs

| What | Task | From |
|---|---|---|
| The kept blind grab (`grab_site_blind_reach_real_d`) on round items, untrained for them | `-Round-Blind-Reach` (model robot) and `-Real` | |
| `grab_round_blind_reach_real_d` | `Scorbi-Grab-Round-Blind-Reach-Real`, 4,096 robots, 1,000 updates, seed 1 | `grab_site_blind_reach_real_d` at 1,000 |
| `grab_round_blind_reach_real_d_b` | the same, seed 2 | the same |

The control is 0115's `grab_site_blind_reach_real_d3` (the same parent trained on in its own task). Each new run is
tested on the round items (model robot, and off-model with 64 tries recorded) and on the boxes (the reach test and
the tolerance reach test as in 0113), the remembered place off by up to 50 / 40 / 20 mm.

## Predictions

"Picks up" and "holds" are over all eight round items, off-model robots, unless said.

| Prediction | How sure |
|---|---|
| The kept blind grab, untrained for them, picks up under 60% of the round items. | 60% |
| It picks up the ping-pong ball (40 mm, wider than any box it met) in under 30% of tries. | 65% |
| `grab_round_blind_reach_real_d` picks up 80% or more of the round items. | 55% |
| It holds 70% or more to the end. | 50% |
| Its worst item is one of the three balls. | 70% |
| On the boxes it holds under 75% to the end in the tolerance reach test (the parent: 89%): it forgets them, as in 2026-12-a. | 60% |
| The two seeds differ by 5 points or more in round items picked up. | 55% |

**What would count as wrong.** If the round-trained grab still holds 85% or more of the boxes, one network can do
both by training in turns, and a second network chosen by the detector's class is not needed. If it picks up under
60% of the round items after 1,000 updates, the blind step from a box grab is not the way to a round one, and the
round grab of 2026-12-a (`Scorbi-Grab-Round-Stand-Twist-Seat-Level`) is the parent to try.
