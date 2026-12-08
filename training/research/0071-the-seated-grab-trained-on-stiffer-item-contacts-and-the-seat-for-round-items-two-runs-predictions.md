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
