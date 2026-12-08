# 0068 · Contacts that resist a twist, in the grab: the kept grabs tested with them, and the standing grab trained with them; predictions

8 December 2026, 10:35 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 48.6 of 58.

## Why

0067 found that every item of this session was pinched on contacts with three dimensions, which cannot resist a
twist: a cube in a shut claw turned up to 160 degrees while the robot walked and was out in 2 to 8 s, whatever the
squeeze. With a fourth dimension on the cube (torsional friction, Newton's default 5 mm) it turned 2 degrees and all
1,024 robots carried it for 10 s. Every grab so far was trained and tested on the three. The shake in the hold
(0051), the swing that loses the item (0060) and the lying down (0066) may be what a network does with an item that
turns in its claw. This note tests that, and trains the standing grab on the four.

## What is new in the code

- `grab.twist_contacts`: gives every item's collider `mjc:condim` 4.
- `Scorbi-Grab-Stand-Twist` and `Scorbi-Grab-Round-Stand-Twist`: the two standing tasks of 0066 with it. Nothing
  else differs: the same inputs, rewards, items, friction cone.

## Two tests and two runs (code: this note's commit, from `/workspace/Scorbi_twist`)

- **A.** The kept box grab (`grab_rate_low_grip_a` at 1,500) tested in `Scorbi-Grab-Stand-Twist`, 1,024 tries of 10 s,
  64 recorded. Against its test in `Scorbi-Grab-Stand` (0066): held for 2 s 94.9%, held standing for 2 s 0%, the body
  45 mm over the floor while holding.
- **B.** The kept round-item grab (`grab_round_a` at 1,500) tested in `Scorbi-Grab-Round-Stand-Twist`, likewise.
  Against 0066: held standing 0%, the body 41 mm.
- **C. `grab_stand_twist_a`:** `Scorbi-Grab-Stand-Twist`, 1,500 updates from `grab_rate_low_grip_a` at 1,500, noise
  0.2, seed 1. It is `grab_stand_a` of 0066 with the one change. `grab_stand_a` has not started yet (the queue is
  at `getup_self_a`), so the two finish within an hour or two of each other.
- **D. `grab_round_stand_twist_a`:** the same for the round items, from `grab_round_a` at 1,500.

C and D run beside the queue, which the owner asked not to be stopped. Two trainings at once will each be slower; the
queue's last run was to end at about 13:12 UTC and nothing may end after 19:30.

| Prediction | How sure |
|---|---|
| A: held for 2 s in 90% of tries or more. | 65% |
| A: held standing for 2 s in under 5%. | 85% |
| A: the body is higher while holding than the 45 mm of the three-dimension test, by 5 mm or more. | 30% |
| B: held for 2 s in 90% or more. | 55% |
| C: held for 2 s in 90% or more. | 60% |
| C: held standing for 2 s in half the tries or more. | 40% |
| C: held standing for 2 s in more tries than `grab_stand_a`. | 55% |
| D: held standing for 2 s in more tries than `grab_round_stand_a`. | 50% |

What each leads to:

- **A holds well and lies down:** the lying is the reward's (0066), not the contacts'; C and `grab_stand_a` say whether
  the standing reward mends it.
- **A holds worse:** the network leans on the turning item in some way; the old grabs are then not for the new
  contacts and C trains it out.
- **C stands and holds:** it is the kept grab, and the end-to-end test is next: grab, the arm to a carry pose, the
  walk on the legs, stop, open (0067).

## Hours

48.6 of 58. A and B take about a minute each. C and D about 50 minutes each alone, more beside the queue.
