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

## Results of the two tests (8 December, 10:42 UTC)

Code `28bde84`, 10:35 to 10:37 UTC. On the GPU: `/workspace/dev/twist/kept_boxes.json`, `kept_round.json`, with 64
recorded tries each beside them.

| | picked up | held 2 s | held to the end | held still 2 s | dropped | fell | held standing 2 s | body while holding |
|---|---|---|---|---|---|---|---|---|
| A boxes, condim 4 | 99.9% | 99.9% | 99.8% | 97.7% | 3.1% | 0 | 0% | 41.5 mm |
| the same on three dimensions (0066) | | 94.9% | | | | | 0% | 45 mm |
| B round items, condim 4 | 98.5% | 97.7% | 95.5% | 87.0% | 11.6% | 2.1% | 0% | 40.4 mm |
| the same on three dimensions (0066) | | 95.9% (0065) | | | | 3.5% (0065) | 0% | 41 mm |

| Prediction | Result |
|---|---|
| A: held for 2 s in 90% or more (65%) | **Right**: 99.9%, five points over its three-dimension tests (94.9% and 96.6%; one test's spread is up to 4). |
| A: held standing for 2 s in under 5% (85%) | **Right**: 0%. |
| A: the body higher while holding by 5 mm or more (30%) | **Wrong**: 41.5 mm, lower. |
| B: held for 2 s in 90% or more (55%) | **Right**: 97.7%. |

- The kept grabs, never trained on these contacts, hold as well or better on them. They can be used as they are in a
  simulator with the fourth dimension.
- They lie down just the same. The lying is the reward's (0066), not the contacts'.
- C (`grab_stand_twist_a`) started at 10:37 UTC, at 3.6 s an update beside the queue: about 11:55 UTC.

## Corrections (8 December, 10:55 UTC)

- "Was out in 2 to 8 s, whatever the squeeze" (under "Why") is looser than 0067: the mean time to the loss by command
  was 2.4 to 7.6 s in its tests 1 and 4, and some walking robots kept the cube for the 10 s (15.6% forward at
  0.36 mph in test 4; 20.3% forward and 28.9% sideways in test 6).
- "Hold as well or better" (results of A and B): for the round items, 97.7% against 95.9% is inside one test's
  spread; for the boxes, 99.9% is 3.3 points over the better of the two earlier tests, also inside it.

## Result of C, `grab_stand_twist_a` (8 December, 13:21 UTC)

EXIT 0 for the training and the test (11:57 UTC), 1,024 tries of 10 s. Checkpoint 1,500, sha256 starts
`dbf5c0826595cf1c`. D (`grab_round_stand_twist_a`) is at 1,290 of 1,500 updates.

| | picked up | held 2 s | held still 2 s | **held standing 2 s** | dropped | fell | body while holding | held time standing | leg joints from the stance | a leg over the rated torque |
|---|---|---|---|---|---|---|---|---|---|---|
| the parent, A above | 99.9% | 99.9% | 97.7% | 0% | 3.1% | 0 | 41.5 mm | 1.4% | 0.74 rad | 1.2% of steps |
| C `grab_stand_twist_a` | 99.8% | 99.6% | 98.3% | **99.6%** | 1.1% | 0.1% | **78.0 mm** | 100% | 0.72 rad | 2.7% |

| Prediction | Result |
|---|---|
| C: held for 2 s in 90% or more (60%) | **Right**: 99.6%. |
| C: held standing for 2 s in half or more (40%) | **Right**: 99.6%. I gave this 40%. |
| C: held standing in more tries than `grab_stand_a` (55%) | Not known: `grab_stand_a` is at 880 of 1,500. |

- **The belly-down hold is mended by the reward for standing.** Every hold is with the body up, 78 mm over the floor
  (it stands at 73.5), on every one of the eight boxes, and nothing of the grab is lost for it.
- It stands tall and not in the walk's stance: the leg joints are as far from the stance (0.72 rad) as when it lay. The
  reward's half for the stance is not earned; the half for the height is.
- Handed to the walk it is carried less often than the lying grab was. That is in 0070's results.

## Result of D, `grab_round_stand_twist_a`, and of C against `grab_stand_a` (8 December, 15:19 UTC)

EXIT 0 for the training and the test (13:36 UTC), 1,024 tries. Checkpoint 1,500, sha256 starts `189f9dbb524182c1`.

| Round items | picked up | held 2 s | held still 2 s | held standing 2 s | dropped | fell | body while holding | item from the grip point | a leg over the rated torque |
|---|---|---|---|---|---|---|---|---|---|
| the parent `grab_round_a`, B above | 98.5% | 97.7% | 87.0% | 0% | 11.6% | 2.1% | 40.4 mm | 12.7 mm | 2.1% of steps |
| D `grab_round_stand_twist_a` | 99.4% | 97.2% | 89.8% | **97.2%** | 8.3% | 1.3% | 79.2 mm | 12.1 mm | 5.0% |

| Prediction | Result |
|---|---|
| C: held standing in more tries than `grab_stand_a` (55%) | **Right**: 99.6% against 10.4% (0066). |
| D: held standing in more tries than `grab_round_stand_a` (50%) | Not known: `grab_round_stand_a` ends at about 15:30 UTC. |

The round items are held standing as the boxes are. Handed to the walk (0070's test): kept to the end of the 10 s
carry in 30.9% of 987 counted tries, 55.6% with the stiffer contact. 0071 has the table.

## The open prediction of D, and a correction (8 December, 17:25 UTC)

`grab_round_stand_a` ended at 15:32 UTC (0066 has its table).

| Prediction | Result |
|---|---|
| D: held standing in more tries than `grab_round_stand_a` (50%) | **Wrong**: 97.2% against 97.8%, each in its own task. |

## Corrections (8 December, 17:25 UTC)

- From C against `grab_stand_a` I took it that the reward for standing needs contacts that resist a twist, and the
  session report said so as finding 25. That is true of the boxes (99.6% against 10.4%) and not of the round items
  (97.2% against 97.8%). The report's finding is rewritten to say which.
