# 0070 · A grab that seats its item at the grip point: one run; predictions

8 December 2026, 11:21 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 49.4 of 58.

## Why

0069: handed to the walk, boxes that the grab held within 6 mm of the grip point were carried for 10 s in 69% of tries
(96% with the stiffer contact), those held 16 mm or more off in 30% (34%). The grab's hold pays the same anywhere
within 40 mm, and the kept grab holds 10 mm off, mean.

## The run

**`Scorbi-Grab-Stand-Twist-Seat`**: `Scorbi-Grab-Stand-Twist` (0068) and one more reward, `held_seated`: while the item
is held, 6 a second times a bell on the item's distance from the grip point, 8 mm wide (1 at the point, 0.57 at 6 mm,
0.21 at 10 mm, 0.02 at 16 mm). The hold itself pays about 12 a second and standing up to 6.

**`grab_seat_a`**: 1,500 updates from `grab_rate_low_grip_a` at 1,500, noise 0.2, seed 1, from `/workspace/Scorbi_seat`
(this note's commit). It is `grab_stand_twist_a` with the one reward added: the same parent, updates, seed and
contacts. It runs beside the two queues (three trainings at once), so it is slow: about 13:00 UTC.

Then its test (1,024 tries, 10 s, 64 recorded), and the hand-over test of 0069 from its end, with the task's contacts
and with the items' contacts at 0.01 s.

The die (16 mm) and the 30 mm boxes cannot sit as the 25 mm cube does: the die's middle between flat fingers is where
it is put, but the wide boxes are pushed out by the fingers' wedge (0067). So the bell will not be reached by all.

| Prediction | How sure |
|---|---|
| Held for 2 s in 90% of tries or more. | 60% |
| The item's middle from the grip point while held: under 7 mm, mean (the parent: 10.4). | 50% |
| It is nearer than in `grab_stand_twist_a` by 2 mm or more. | 60% |
| Held standing for 2 s within 10 points of `grab_stand_twist_a` either way. | 50% |
| Handed to the walk: kept to the end of the 10 s carry in more tries than `grab_stand_twist_a`, by 10 points or more. | 45% |
| Handed to the walk with the items' contacts at 0.01 s: kept in 85% or more. | 35% |

What each leads to:

- **Seated and carried:** it is the kept grab for boxes, and the round items get the same reward next session.
- **Seated and not carried more:** the seat was standing in for the item's kind; the carry needs its own training.
- **Not seated:** the bell is too narrow to be found from 10 mm off, or the fingers cannot seat these boxes.

## Hours

49.4 of 58. Nothing queued ends after 19:30 UTC.
