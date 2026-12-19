# 0120 · The blind grab picks up eight round items in ten untrained, nine trained, and keeps most of the boxes; results

18 December 2026, 14:37 UTC. Instance 64350780, session 2026-12-d. Predictions: 0116. Code `be0841d` in
`/workspace/Scorbi_d2`. The wave ran from 12:07 to 13:42 UTC.

Picked up / held to the end / dropped / knocked away (fell), in %, 1,024 robots, 10 s, the remembered place off by
up to 50 / 40 / 20 mm. The round items are `ROUND`'s eight capsules: a ping-pong ball (40 mm), a bouncy ball (25),
a marble (16), an AA and an AAA battery, the end of a glue stick, a lip balm and a crayon. They roll when touched.
"Off-model" is the `-Real` task's robots, half of them reading their joints one step late.

| Network | Round, model robot | Round, off-model robots | Boxes, reach test (model robot) | Boxes, tolerance reach test |
|---|---|---|---|---|
| `grab_site_blind_reach_real_d` (never met a round item) | 79/75/7/20 (3) | 79/74/8/18 (5) | 93/91/11/4 | 93/89/16/4 |
| `grab_site_blind_reach_real_d3` (the control, 0118) | | | 94/92/11/3 (2) | 94/91/15/3 (3) |
| `grab_round_blind_reach_real_d` (1,000 on round items, seed 1) | 88/81/8/12 (2) | 89/80/11/10 (3) | 91/85/27/6 (2) | 91/83/31/5 (4) |
| `grab_round_blind_reach_real_d_b` (seed 2) | 87/80/13/11 (2) | 86/78/12/12 (3) | 90/84/28/1 (4) | 90/85/30/3 (4) |

Picked up, by item, off-model robots (128 robots an item):

| Network | Ping-pong | Bouncy | Marble | AA | AAA | Glue stick | Lip balm | Crayon |
|---|---|---|---|---|---|---|---|---|
| `reach_real_d`, untrained for them | 78 | 74 | 71 | 82 | 70 | 83 | 86 | 90 |
| `round_real_d` | 84 | 87 | 85 | 91 | 87 | 88 | 94 | 94 |
| `round_real_d_b` | 77 | 86 | 81 | 83 | 83 | 94 | 90 | 93 |

- **A grab that has only ever met boxes picks up 79% of the round items, blind, on the model robot and off it**, and
  holds 74 to 75% to the end. What it does wrong is knock them away: 18 to 20% of tries (boxes: 4%). No item is
  under 70%, the 40 mm ball included, which is wider than any box it trained on.
- **1,000 updates on the round items take it to 86 to 89% picked up and 78 to 80% held**, with the item knocked away
  in 10 to 12%. The two seeds are 3 points apart. The balls stay the worst (77 to 87%); the rods are 83 to 94%.
- **It keeps most of the boxes: 83 and 85% held in the tolerance reach test, where the control has 91%.** It picks
  them up as often (90 to 91%) and drops them twice as often (30 to 31% of tries against 15%). In session 2026-12-a a
  grab trained on the round items held boxes in half its tries; this one, blind and trained on off-model robots,
  loses 6 to 8 points.
- 0116's "what would count as wrong" is at its line: 83 and 85% of boxes held, against the 85% I set. So whether one
  network can have both by training in turns is worth a run: 0119.

**Kept: nothing new yet.** `grab_round_blind_reach_real_d` at 1,000 is the best grab of round items there is, and it
has never met joint readings more than one step late; 0119 trains the kept late grab on them.

| Prediction of 0116 | How sure | Result |
|---|---|---|
| The kept blind grab, untrained for them, picks up under 60% of the round items. | 60% | **Wrong.** 79%. |
| It picks up the ping-pong ball in under 30% of tries. | 65% | **Wrong.** 78% (70% on the model robot). |
| `grab_round_blind_reach_real_d` picks up 80% or more of the round items. | 55% | **Right.** 89% (seed 2: 86%). |
| It holds 70% or more to the end. | 50% | **Right.** 80% (78%). |
| Its worst item is one of the three balls. | 70% | **Right.** The ping-pong ball, in both seeds. |
| On the boxes it holds under 75% in the tolerance reach test: it forgets them. | 60% | **Wrong.** 83% (85%). |
| The two seeds differ by 5 points or more in round items picked up. | 55% | **Wrong.** 3 points. |

Three right, four wrong. The four wrong ones all expected the grab to be more particular about shape than it is: I
took 2026-12-a's result, from a grab that saw its item and trained on the model robot, for this one's.

## Not known

- A round item that is not a capsule: a bottle cap, a coin, a key, a sock (four of the detector's ten classes).
  Nothing here can make them.
- The round items with readings more than one step late, and after a walk-up: no end-to-end test has a round item.
- Whether the ping-pong ball's 77 to 84% is the claw's 53 degrees of opening or the ball rolling: not looked at.
