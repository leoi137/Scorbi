# 0066 · While it holds, the robot lies on its belly: no try of 1,024 holds for 2 s with the body standing; nothing paid for standing, and the cost on a high carry is paid partly by lying down; two runs with a reward for a standing hold

8 December 2026, 09:47 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 47.8 of 58.

**From the owner, 09:35 and 09:45 UTC.** Two frames of the grab clips: the robot flat on its belly with its legs out
while it holds. "Here is the biggest issue with the grab." The goal is to grab, then be told to walk and turn while
holding, then drop. He approved the approach below, gave 6 to 7 GPU hours on top of the 52 (the ceiling is now 58
hours, 8 December 20:00 UTC), asked that the queue not be stopped, and asked that everything learned is documented,
pushed and merged.

## What I had not measured

Every grab test so far gave the body's height at the first hold (66 to 84 mm; it stands at 73.5) and never during the
hold. The clips I rendered and sent show the body down, and I read the item's numbers and not the picture. From the 64
recorded tries of each run (`grab_look12.py`, a scratch script), the body's origin over the floor while the item is
held:

| | `grab_filter_a` | `grab_rate_b` | `grab_rate_low_a` | `grab_round_a` |
|---|---|---|---|---|
| Body over the floor while held, mean | 57 mm | 52 mm | 45 mm | 40 mm |
| Held steps with it under 40 mm | none | none | 52% | 92% |

The belly is on the floor at about 40 mm. Two causes, both mine:

- **No grab reward says anything about the body once the item is up.** The hold pays for the item's height, its
  stillness and the squeeze. A body on the floor is the stillest thing to hold from, and costs the legs no torque.
- **The cost on a high carry (0060) made it worse**: 52 mm → 45 mm → 40 mm. The cost is on the item's height over the
  floor, and lowering the body lowers the item. 0060 named what it could not be paid by ("not picking up") and missed
  this.

`check_grab.py` now gives it for all 1,024 tries: `held_standing_2s` (an unbroken 2 s held with the body's origin at
85% of its standing height or more, 62 mm, the get-up's line), and under `while_held` the body's height, the share of
held time standing, and how far the leg joints are from the walk's stance.

**The controls**, each kept grab at 1,500 in its new task (the same scene; only the reward differs, which a test does
not read). EXIT 0 both.

| | Boxes: `grab_rate_low_grip_a` | Round: `grab_round_a` |
|---|---|---|
| Held for 2 s | 94.9% | 95.0% |
| **Held standing for 2 s** | **none of 1,024** | **none of 1,024** |
| Share of held time standing | 4% | 5% |
| Body over the floor while held | 45 mm | 41 mm |
| Leg joints from the stance while held, mean | 0.71 rad | 0.75 rad |
| Body over the floor at the first hold | 66 mm | 84 mm |

One more thing these say: this third test of `grab_rate_low_grip_a` gives "held still" 77.7%; the first two gave 82.1
and 81.9%. So a test of 1,024 tries can differ from another of the same checkpoint by 4 points, not the 1.7 of 0063.

## The task: `Scorbi-Grab-Stand` and `Scorbi-Grab-Round-Stand` (`grab.py`)

`Scorbi-Grab-Rate-Low-Grip` (boxes) and `Scorbi-Grab-Round` (round items) with one more reward, `held_standing`, at
6 a second (the hold pays about 12): while the item is held, 0 with the body's origin at 45 mm or lower, rising to 1
at the standing height; half of it for the height alone, half more by how near the 12 leg joints are to the walk's
stance. It pays nothing before the item is up, so it cannot be earned by not picking up; the price on the body's
motion at every step is what stopped the pick-up before (0055).

Six updates from nothing with 512 robots: EXIT 0 both. (The first test of the controls stopped with an error: my new
measure of the legs took its joints from a setting that only a reward manager fills in. They are found by name now.)

## Two runs (queue `q_stand1.sh`, from `/workspace/Scorbi_dev`, code commit: this note's, behind `q_last1.sh`)

1. **`grab_stand_a`**: `Scorbi-Grab-Stand`, 1,500 updates from `grab_rate_low_grip_a` at 1,500.
2. **`grab_round_stand_a`**: `Scorbi-Grab-Round-Stand`, 1,500 updates from `grab_round_a` at 1,500.

Seed 1, action noise starting at 0.2, each tested in its own task with 64 tries recorded and with every item at
friction 0.8. Controls: the table above; and for what 1,500 more updates do without the reward, `grab_rate_low_grip_b`
(0065) and `grab_round_c` (0065, running before these).

| Prediction, each in its own task | How sure |
|---|---|
| `grab_stand_a`: held standing for 2 s in half the tries or more (none now). | 50% |
| `grab_stand_a`: the body is 62 mm or more over the floor while held, mean (45 mm). | 50% |
| `grab_stand_a`: held for 2 s in 90% of tries or more (94.9 to 96.6%). | 55% |
| `grab_stand_a`: fell in under 1% of tries (none). | 60% |
| `grab_stand_a`: the item's underside while held is under 70 mm over the floor (55 mm). | 55% |
| `grab_round_stand_a`: held standing for 2 s in half the tries or more (none now). | 45% |
| `grab_round_stand_a`: held for 2 s in 88% of tries or more (95.0 to 95.9%). | 50% |

What each result leads to:

- It holds standing and as often: these are the kept grabs. A clip for the owner. Then the carry: the kept walk
  network on the 12 leg joints with the arm and claw holding the item, tested before anything is trained for it.
- It stands and loses the item more often: the hold from a standing body is harder for this arm. The recorded tries,
  for where the arm and the item are, before the weight is changed.
- It still lies: the reward is too small against what lying earns. The logged reward terms of a lying and a standing
  hold are compared before it is raised.

## Hours

47.8 of 58. `q_last1.sh` ends at about 11:36 UTC, `grab_stand_a` with its tests at about 12:24, `grab_round_stand_a` at
about 13:12.
