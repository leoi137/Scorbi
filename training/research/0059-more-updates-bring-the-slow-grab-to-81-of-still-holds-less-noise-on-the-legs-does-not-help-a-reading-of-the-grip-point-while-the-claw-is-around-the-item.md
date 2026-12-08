# 0059 · 1,500 more updates bring the slow grab to 81% of still holds; less noise on the legs does not help; a reading of the grip point while the claw is around the item

8 December 2026, 03:20 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 41.3 of 52. Results of
`grab_rate_b` and `grab_rate_quiet_a` (0056). `grab_rate_covered_a` (0057) is at update 1,100 of 1,500 and is the next
note's; all I have seen of it is its reward in training (51 at update 1,000; `grab_rate_b` had 56). vast.ai's API
reports the instance "offline" again, as on 7 December; it answers over ssh and trains.

## Results, each `Scorbi-Grab-Rate`, 1,500 updates from `grab_rate_a` at 1,500

`check_grab.py`, 1,024 robots (128 a box), 10 s, tries from the floor, wrong sight. Both EXIT 0, no reward that was
not a number. In Drive: copying as this is written.

| | `grab_rate_a` (0056) | `grab_rate_b`: nothing changed | `grab_rate_quiet_a`: the bonus for noise at a tenth |
|---|---|---|---|
| Picked up | 99.8% | every try | 99.9% |
| **Held still for 2 s, the eight boxes** | 76.7% | **80.7%** | 74.1% |
| The same, every box at friction 0.8 | 72.4% | 71.3% | 74.5% |
| The 16 mm box, held still | 51% | 63% | 65% |
| The worst box | flat, 68% | 30 mm, 73% | flat, 63% |
| First hold, mean | 0.86 s | 0.78 s | 0.85 s |
| The body's turning up to the first hold, mean, and each robot's fastest | 1.6 and 3.8 rad/s | 1.8 and 4.2 | 1.7 and 3.8 |
| Fastest joint speed: legs, arm, claw (the servo gives 9.6) | 5.2, 3.4, 3.2 rad/s | 5.3, 3.4, 3.3 | 5.2, 3.6, 3.3 |
| Leg motors over the rated torque, share of steps | 3.8% | 3.2% | 3.7% |
| Robots with a leg at its torque limit at some moment | 90.5% | 78% | 93% |
| Holds started, a robot in 10 s | 2.9 | 2.7 | 2.8 |
| Dropped to the floor after a hold, at least once | 52% | 44% | 47% |
| Claw's torque while held (rated 0.36) | 0.19 N m | 0.14 | 0.15 |
| Body's path in 10 s | 0.52 m | 0.44 m | 0.51 m |
| Fell | 0.2% | 0.1% | 0.1% |
| Leg joints' action noise at the end, mean of 12 | 0.92 | 0.82 | **0.17** |
| Reward in training at the end | 50 | 55 | 62 |
| Checkpoint 1,500, sha256 starts | `4affc175a1c41cc5` | `19fd7d93220c6151` | `a9aa94b8aee3d7e9` |

| Prediction (0056) | How sure | Result |
|---|---|---|
| `grab_rate_b`: held still for 2 s in 80% of tries or more. | 40% | Held: 80.7%. |
| `grab_rate_b`: the first hold still comes at 0.7 s or later. | 75% | Held: 0.78 s. |
| `grab_rate_b`: the leg joints' noise at the end is 0.9 or more. | 65% | Not held: 0.82. |
| `grab_rate_quiet_a`: the leg joints' noise at the end is under 0.5. | 65% | Held: 0.17. |
| `grab_rate_quiet_a`: picked up in 99% of tries or more. | 80% | Held: 99.9%. |
| `grab_rate_quiet_a`: held still for 2 s in 80% of tries or more. | 45% | Not held: 74.1%. |
| `grab_rate_quiet_a`: held still in 3 points more of the tries than `grab_rate_b`. | 40% | Not held: 6.6 points fewer. |
| `grab_rate_quiet_a`: dropped at least once in under 45% of tries. | 35% | Not held: 47%. |

- **The legs' noise in training is not what costs the hold.** At a tenth of the bonus the legs' noise is a fifth,
  the reward in training is higher (the body is not shaken there) and the test, which has no noise, is no better:
  6.6 points behind in its own task, 3 ahead with every box at friction 0.8. By 0056's rule the two are alike. The
  bonus stays at the settings' 0.005.
- **More updates gave 4 points in one test and nothing in the other** (80.7% from 76.7%; 71.3% from 72.4% at friction
  0.8). Two tests of one checkpoint have differed by 2 points (0055), so this is a small gain or none. The reward in
  training was flat from update 750 on. A long run of the same is not what the grab needs.
- **The kept slow grab is `grab_rate_b` at 1,500 updates**: no joint over the servo's speed, the arm off its torque
  limit, the claw at 0.14 N m, and 5 points behind the grab with no limit (`grab_items_a` at 750: 85.0%).
- **The item still slides out of a shut claw** in both (64% and 71% of the times a hold ends in the 64 recorded
  tries; the claw opens first in 7% and 3%), 1.8 and 1.9 times a robot in 10 s. And one thing 0057 did not say: in
  the runs with the limit the item is higher when it goes than when the hold began (52 to 81 mm over where it rests
  in `grab_rate_b`, 55 to 85 in `grab_rate_a`), 31 mm under the grip point and so clear of the fingers. The arm goes on
  up through the hold and the item is left behind out of the fingers' open side.

## A second reading for the hold: `Scorbi-Grab-Rate-Grip`

0057's answer if the frozen sighting of `Scorbi-Grab-Rate-Covered` falls short: while the item is within 40 mm of the
point between the fingers, the policy is told the item is at that point, in the body's frame
(`item_pos_seen_or_grip`). A robot knows where its grip point is from its joints. Outside 40 mm it is `Scorbi-Grab-Seen`'s
wrong sight, as before.

Untrained, `grab_rate_b` tested with it (256 robots): picked up 99.2%, held still for 2 s 71.5%, 3.2 holds started,
body's path 0.66 m, fell 0.4%. With the frozen sighting `grab_rate_a` held still in 10.9% untrained (0057). The policy
can use this reading as it is. It does not, untrained, keep the body any stiller: 0.66 m against 0.44. That is
against what 0057 thought happens (the claw chasing a wrongly seen item), if weakly: the policy never trained on it.

Which of the two readings the next grab run has is decided by `grab_rate_covered_a`'s test, in the next note, before
it is queued.

## Hours

41.3 of 52. `grab_rate_covered_a` ends with its tests at about 03:38 UTC; `getup_a` (0058) runs from then to about
04:20.

## Corrections, 8 December 03:22 UTC

- The row "The worst box" left the 16 mm box out without saying so. With it, the worst box is the 16 mm one in
  `grab_rate_a` (51%) and in `grab_rate_b` (63%), and the flat one in `grab_rate_quiet_a` (63%). The row's numbers
  are the worst of the other seven.
- "31 mm under the grip point" is `grab_rate_a`'s median (0057's script, which was run on that run only), not
  `grab_rate_b`'s.
