# 0071 · The seated grab trained on stiffer item contacts, and the seat for round items: two runs; predictions

8 December 2026, 13:21 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 51.4 of 58.

## Why

0070: the grab with a reward for the seat, handed to the walk, keeps its box through 10 s of walking in 53% of tries,
and in 78% when the items' contacts are given a time constant of 0.01 s for the carry. That grab was trained on the
default contact (0.02 s). Two questions for the hours left: does a grab trained on the stiffer contact do better still
when it is carried on it, and does the seat's reward do for the round items what it did for the boxes.

## What is new in the code

- `grab.stiff_contacts`: every item's collider gets `mjc:solref` (0.01, 1).
- `Scorbi-Grab-Stand-Twist-Seat-Stiff`: `Scorbi-Grab-Stand-Twist-Seat` with it.
- `Scorbi-Grab-Round-Stand-Twist-Seat`: `Scorbi-Grab-Round-Stand-Twist` with the reward `held_seated` of 0070.

Both ran 3 updates with 512 robots (EXIT 0) before this note.

## Two runs, side by side, from `/workspace/Scorbi_next` (this note's commit)

- **E. `grab_seat_stiff_a`:** `Scorbi-Grab-Stand-Twist-Seat-Stiff`, 1,500 updates from `grab_rate_low_grip_a` at 1,500,
  noise 0.2, seed 1. `grab_seat_a` with the one change.
- **F. `grab_round_seat_a`:** `Scorbi-Grab-Round-Stand-Twist-Seat`, 1,500 updates from `grab_round_a` at 1,500, noise
  0.2, seed 1. `grab_round_stand_twist_a` (0068, D, ending now) with the one change.

Each is then tested, and handed to the walk by `q_hand2.sh` as in 0070, with the default item contact in the carry and
with the stiffer one. With three or four trainings on the GPU an update takes about 4 s: both end at about 15:10 UTC.

| Prediction | How sure |
|---|---|
| E: held for 2 s in 90% of tries or more. | 70% |
| E: held standing for 2 s in 90% or more. | 65% |
| E, handed to the walk on the stiffer contact: kept to the end of the carry in more tries than `grab_seat_a`'s 77.5%. | 45% |
| E, the same: kept in 85% or more. | 25% |
| F: held for 2 s in 90% or more. | 55% |
| F: held standing for 2 s in half the tries or more. | 60% |
| F, handed to the walk on the stiffer contact: kept in more tries than `grab_round_stand_twist_a`, by 10 points or more. | 45% |

What each leads to:

- **E carries better:** the stiffer contact becomes the grab's setting, and E the kept grab for boxes.
- **E carries no better:** the grab does not need to see the contact it will be carried on; `grab_seat_a` stays.
- **F carries better than D:** the kept round-item grab, standing.
- **F does not:** round items roll in the pinch and a seat by distance is not what holds them.

## Hours

51.4 of 58. Nothing here ends after 16:00 UTC; the ceiling for a run's end is 19:30.

## Results (8 December, 15:19 UTC)

Both: EXIT 0 for the training and the test (15:07 UTC), 1,024 tries of 10 s, then the hand-over by `q_hand2.sh`
(15:10 and 15:13 UTC; `/workspace/dev/hand/<name>.*`). Checkpoints at 1,500: `grab_seat_stiff_a` sha256 starts
`c3d57ed651dfb119`, `grab_round_seat_a` `2d9646e2b4df8684`.

| Boxes | held 2 s | held standing 2 s | dropped | fell | item from the grip point | claw's torque | a leg over the rated torque |
|---|---|---|---|---|---|---|---|
| `grab_seat_a` (0070) | 99.9% | 99.9% | 2.2% | 0.1% | 9.0 mm | 0.133 N m | 8.1% of steps |
| E `grab_seat_stiff_a`, on its own stiffer contact | 99.2% | 99.2% | 1.4% | 0 | 9.6 mm | 0.223 N m | 2.8% |

| Round items | held 2 s | held standing 2 s | dropped | fell | item from the grip point | body while holding |
|---|---|---|---|---|---|---|
| D `grab_round_stand_twist_a` (0068) | 97.2% | 97.2% | 8.3% | 1.3% | 12.1 mm | 79.2 mm |
| F `grab_round_seat_a` | 98.8% | 98.8% | 7.3% | 1.1% | 11.7 mm | 75.4 mm |

Handed to the walk:

| | `grab_seat_a` | E `grab_seat_stiff_a` | D `grab_round_stand_twist_a` | F `grab_round_seat_a` |
|---|---|---|---|---|
| Tries counted | 1,016 | 1,008 | 987 | 1,000 |
| Kept through the hand-over | 93.4% | 94.2% | 86.2% | 91.8% |
| Kept to the end of the 10 s carry | 53.3% | 53.6% | 30.9% | 36.8% |
| Put down | 51.6% | 51.1% | 22.6% | 27.0% |
| Stiffer contact: kept through the hand-over | 95.7% | 96.9% | 91.3% | 94.2% |
| **Stiffer contact: kept to the end of the carry** | 77.5% | 76.8% | 55.6% | **62.2%** |
| Stiffer contact: put down | 75.3% | 73.8% | 38.9% | 45.0% |
| Fell | 0 | 0 | 0.1% | 0 |

F, stiffer contact, by item: ping-pong ball 56%, bouncy ball 77%, marble 61%, AA battery 55%, AAA 46%, glue stick 84%,
lip balm 74%, crayon 44%. By command: stand 88%, forward 75% and 67%, backward 59%, sideways 63%, turns 42% and 35%,
forward and turn 69%.

| Prediction | Result |
|---|---|
| E: held for 2 s in 90% or more (70%) | **Right**: 99.2%. |
| E: held standing for 2 s in 90% or more (65%) | **Right**: 99.2%. |
| E, handed to the walk on the stiffer contact: kept in more tries than `grab_seat_a`'s 77.5% (45%) | **Wrong**: 76.8%. |
| E, the same: kept in 85% or more (25%) | **Wrong**. |
| F: held for 2 s in 90% or more (55%) | **Right**: 98.8%. |
| F: held standing for 2 s in half or more (60%) | **Right**: 98.8%. |
| F, handed to the walk on the stiffer contact: more than D by 10 points or more (45%) | **Wrong**: 6.6 points (62.2% against 55.6%). |

By 0071's rules:

- **E carries no better: the grab does not need to be trained on the contact it is carried on.** `grab_seat_a` stays
  the kept grab for boxes. E's legs are over the rated torque a third as often (2.8% of steps against 8.1%); one
  test each, cause not looked at.
- **F is the kept grab for round items, standing:** `grab_round_seat_a` at 1,500. It holds as often as D, falls no
  more, and is carried in more tries by 6 to 7 points on both contacts, which is more than the 1 point between three
  runs of one hand-over test (0069) and less than I predicted.
- "Put down" for round items still undercounts: a ball rolls after the claw opens (0069).
- The turns lose the round items most (42% and 35% kept against 75% walking forward).
