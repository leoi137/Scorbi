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

## Results (8 December, 13:21 UTC)

`grab_seat_a`: EXIT 0 for the training and the test (13:05 UTC), 1,024 tries of 10 s. Checkpoint 1,500, sha256 starts
`8897c9c040e2fcde`. Its control `grab_stand_twist_a` is in 0068.

| | held 2 s | held still 2 s | held standing 2 s | dropped | fell | body while holding | item from the grip point while held | claw's torque | a leg over the rated torque |
|---|---|---|---|---|---|---|---|---|---|
| `grab_stand_twist_a` | 99.6% | 98.3% | 99.6% | 1.1% | 0.1% | 78.0 mm | 9.6 mm | 0.156 N m | 2.7% of steps |
| `grab_seat_a` | 99.9% | 99.1% | 99.9% | 2.2% | 0.1% | 79.1 mm | 9.0 mm | 0.133 N m | 8.1% |

**Handed to the walk** (0069's test, by the queue `q_hand1.sh`: a new 10 s run of the grab, then the carry from its end,
with the task's item contacts and with them at a time constant of 0.01 s; `/workspace/dev/hand/<name>.*`):

| | the kept grab, lying (0069, A and A3) | `grab_stand_twist_a` | `grab_seat_a` |
|---|---|---|---|
| Holding at the end of the grab (the tries counted) | 1,024 | 1,014 | 1,016 |
| The body then | 39.2 mm | 78.0 mm | 79.8 mm |
| Kept through the hand-over | 92.6% | 87.8% | 93.4% |
| **Kept to the end of the 10 s carry** | 48.3% | 36.7% | **53.3%** |
| Put down | 47.6% | 35.2% | 51.6% |
| Fell | 0 | 0 | 0 |
| Stiffer contact: kept through the hand-over | 94.0% | 94.5% | 95.7% |
| **Stiffer contact: kept to the end of the carry** | 71.5% | 63.2% | **77.5%** |
| Stiffer contact: put down | 70.2% | 61.8% | 75.3% |

`grab_seat_a`, stiffer contact, by command: stand 94%, forward 78% and 80%, backward 75%, sideways 82%, turns 68% and
69%, forward and turn 73%. By item: the die 41%, the 20 mm box 72%, the 25 mm cubes 91%, 85%, 85%, the 30 mm box 84%,
the tall box 91%, the flat box 70%. The walk does 0.89 to 1.03 of what it is told.

How many tries had the item how far from the grip point at the hand-over, and of those how many were kept (stiffer
contact):

| | under 6 mm | 6 to 9 | 9 to 12 | 12 to 16 | 16 or more |
|---|---|---|---|---|---|
| the kept grab, lying: tries | 187 | 186 | 238 | 276 | 137 |
| `grab_stand_twist_a`: tries | 169 | 275 | 228 | 244 | 98 |
| `grab_seat_a`: tries | 255 | 278 | 211 | 202 | 70 |
| `grab_seat_a`: kept | 91% | 85% | 73% | 64% | 51% |
| `grab_stand_twist_a`: kept | 85% | 76% | 62% | 46% | 35% |

| Prediction | Result |
|---|---|
| Held for 2 s in 90% or more (60%) | **Right**: 99.9%. |
| The item from the grip point while held under 7 mm, mean (50%) | **Wrong**: 9.0 mm. |
| Nearer than in `grab_stand_twist_a` by 2 mm or more (60%) | **Wrong**: 0.6 mm in the mean. |
| Held standing for 2 s within 10 points of `grab_stand_twist_a` (50%) | **Right**: 99.9% against 99.6%. |
| Handed to the walk: kept in more tries than `grab_stand_twist_a` by 10 points or more (45%) | **Right**: 16.6 points (53.3% against 36.7%). |
| Handed to the walk with the stiffer contact: kept in 85% or more (35%) | **Wrong**: 77.5%. |

### What this says

- **`grab_seat_a` at 1,500 is the kept grab for boxes.** It picks up and holds standing in 99.9% of tries, and handed
  to the walk it is the best of the three: 53% of items through the hand-over and 10 s of walking and turning, 78%
  with the stiffer contact. Its cost: a leg is over the servo's rated torque on 8% of steps, three times the
  control's.
- **The reward moved the seat only a little in the mean (0.6 mm) and more at the ends:** half as many more tries within
  6 mm (255 against 169), fewer 16 mm or more off (70 against 98). The bell is narrow against a start 10 mm off, as
  0070 feared.
- **The seat is not the whole of what the reward bought.** At the same distance from the grip point its items are
  kept more often than the control's, in every column. Something else about its hold is better for a walk, and the
  mean distance does not say what. Not looked at.
- **A grab that holds standing is carried less often than one that lies** (36.7% against 48.3%, 63.2% against 71.5%),
  with the items as near the grip point. I expected standing to help the hand-over, since the walk has less to do. It
  loses more in the hand-over itself (87.8% kept against 92.6%): the body comes down from 78 mm to the walk's 62 mm
  while the arm swings up. Not tested further.

### What the standing hold looks like (8 December, 13:29 UTC)

"Held standing" in the test is the body's height: its origin 62 mm or more over the floor. It does not measure
whether the body is level. In the 64 recorded tries of `grab_seat_a` (`grab_pitch.py` in the orb's scratch, the last
5 s of each try), the body's origin is 80 mm up and the body is **tilted 21 degrees from level**, mean (median 20),
nearly all of it to one side: 3 degrees of it is nose down. The lying grab it was built on is level (2 degrees) at
40 mm. So the belly is off the floor and the body leans over on its legs with the arm reaching down beside it. It is
not the walk's level stand, which fits the leg joints being 0.64 rad from the stance.

The walk levels it in the hand-over: in every counted try the body is at the walk's height when the command starts.
A clip of one try, the grab's 10 s and then the carry (episode 38 of `/workspace/dev/hand/grab_seat_a_grab` and
`grab_seat_a_carry`: the 25 mm cube of 50 g, told to turn right at 1 rad/s, kept and put down):
`standing_grab_turn_drop.mp4` in the orb's `.amp/in/artifacts/carry/`.

For the next session: the standing reward's half for the stance was not earned by either standing grab. A reward for
a level body while holding (the walk's own `flat_orientation` term) is the direct way to ask for it.
