# 0073 · A second seed of the level hold, for boxes and for round items: two runs; predictions

8 December 2026, 17:18 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 55.4 of 58.

## Why

0072's three runs ended at 17:08 to 17:16 UTC (results in 0072). The reward for a level body worked on one seed each:
`grab_level_a` holds standing and level for 2 s in 99.7% of 1,024 tries (tilt 0.8 degrees, 19.7 before) and
`grab_round_level_a` in 99.1% (0.9 degrees). The second seed of the grab before it, `grab_seat_b`, holds as often as
the first (100%) but is carried in fewer tries by 12 to 14 points (39.6% against 53.3%; stiffer contact 65.1% against
77.5%). So a grab's hold repeats across two seeds and how often it is carried does not, and `grab_level_a`'s 58.9% and
78.2% are one seed. The get-up taught the same (0065). Before the session ends the level hold gets its second seed.

## No new code

The tasks, the test and the hand-over test are 0072's, from `/workspace/Scorbi_level` (training code of `d9ce265`).
Only the seed changes. Two runs, not three, so that they end near 18:50 UTC and nothing runs past 19:30.

## Two runs, side by side

- **J. `grab_level_b`:** `Scorbi-Grab-Stand-Twist-Seat-Level`, 1,500 updates from `grab_rate_low_grip_a` at 1,500,
  noise 0.2, seed 2. `grab_level_a` with the seed changed.
- **K. `grab_round_level_b`:** `Scorbi-Grab-Round-Stand-Twist-Seat-Level`, 1,500 updates from `grab_round_a` at
  1,500, noise 0.2, seed 2. `grab_round_level_a` with the seed changed.

Each is tested and handed to the walk (`q_hand4.sh`, as 0070).

| Prediction | How sure |
|---|---|
| J: held standing and level for 2 s in 90% of tries or more (`grab_level_a`: 99.7%). | 75% |
| J: the body's tilt while held is under 5 degrees, mean (0.8). | 70% |
| J, handed to the walk on the stiffer contact: kept to the end of the carry within 8 points of `grab_level_a`'s 78.2% either way (the two seeds of the seated grab are 12.4 apart). | 45% |
| K: held standing and level for 2 s in 90% or more (`grab_round_level_a`: 99.1%). | 70% |
| K, handed to the walk on the stiffer contact: kept within 8 points of `grab_round_level_a`'s 60.4% either way. | 50% |
| J and K: no robot falls in the carry. | 85% |

What each leads to:

- **J and K level:** the level reward is the recipe for a standing hold on two seeds; the kept grab of each kind is
  the seed that is carried in more tries, and the report gives the spread between seeds beside every carry number.
- **J or K not level:** the level hold is one lucky seed, as the first get-up was; the report says so and the next
  session starts with more seeds, not with a new reward.
- **Carried 8 points or more apart:** a carry number from one seed cannot rank two grabs; comparisons of grabs by the
  carry (0070, 0071) hold only where the gap is larger than the spread.

## Hours

55.4 of 58. These are the last runs of the session; nothing is started after them.

## Results (8 December, 19:20 UTC)

EXIT 0 for both trainings (18:31 UTC; about 2.9 s an update with two on the GPU, not the 4 s I planned with) and for
every test and hand-over (`done_q4.txt`, 18:34 and 18:36). 1,024 tries of 10 s each. Checkpoints at 1,500, sha256
starts: J `b33c3fdfcdee5c54`, K `5179e98db20b235b`.

| Each in its own task | picked up | held 2 s | held still 2 s | **held standing and level 2 s** | dropped | fell | body while holding | **tilt while holding** | a leg over the rated torque |
|---|---|---|---|---|---|---|---|---|---|
| G `grab_level_a`, seed 1 (0072) | 99.9% | 99.7% | 98.8% | 99.7% | 2.3% | 0.1% | 79.8 mm | 0.8 deg | 7.9% of steps |
| J `grab_level_b`, seed 2 | 99.9% | 99.9% | 99.4% | **99.9%** | 2.1% | 0 | 76.1 mm | **0.7 deg** | 13.5% |
| H `grab_round_level_a`, seed 1 (0072) | 99.5% | 99.1% | 91.8% | 99.1% | 9.1% | 0.6% | 77.0 mm | 0.9 deg | 9.3% |
| K `grab_round_level_b`, seed 2 | 99.6% | 99.4% | 91.3% | **99.4%** | 7.6% | 0.5% | 91.2 mm | **0.6 deg** | 9.0% |

J holds every box in 99.2% of tries or more; K the ping-pong ball in 96.9% and the other seven in 98.4% or more.

Handed to the kept walk (0070's test):

| | holding at the hand-over | kept through the hand-over | **kept to the end of the carry** | put down | stiffer contact: through the hand-over | **stiffer contact: kept to the end** | stiffer contact: put down | fell |
|---|---|---|---|---|---|---|---|---|
| G `grab_level_a` (0072) | 1,020 of 1,024 | 95.5% | 58.9% | 57.1% | 96.1% | 78.2% | 76.5% | 0 |
| J `grab_level_b` | 1,016 | 93.5% | **52.0%** | 50.4% | 95.0% | **74.4%** | 73.0% | 0 |
| H `grab_round_level_a` (0072) | 1,004 | 93.3% | 34.7% | 24.2% | 95.6% | 60.4% | 40.1% | 0 |
| K `grab_round_level_b` | 1,005 | 91.8% | **33.2%** | 22.6% | 94.7% | **58.3%** | 37.3% | 1 of 1,005 on the stiffer contact |

J, stiffer contact, by command: stand 95%, forward 83% and 75%, backward 69%, sideways 65%, turns 69% and 64%, forward
and turn 74%. By box: the 16 mm cube 41%, the flat 30 x 30 x 18 mm box 69%, the other six 75 to 85%. By how far the
item sat from the grip point at the hand-over: within 6 mm 93%, 6 to 9 mm 87%, 9 to 12 mm 68%, 12 to 16 mm 60%, further
36%.

K, stiffer contact, by command: stand 92%, forward 70% and 72%, backward 54%, sideways 51%, turns 41% and 34%, forward
and turn 51%. On the default contact K keeps its item through 5% and 3% of the turns.

| Prediction | Result |
|---|---|
| J: held standing and level for 2 s in 90% or more (75%) | **Right**: 99.9%. |
| J: the tilt while held under 5 degrees, mean (70%) | **Right**: 0.7 degrees. |
| J, stiffer contact: kept to the end within 8 points of 78.2% (45%) | **Right**: 74.4%, 3.8 under. |
| K: held standing and level for 2 s in 90% or more (70%) | **Right**: 99.4%. |
| K, stiffer contact: kept within 8 points of 60.4% (50%) | **Right**: 58.3%, 2.1 under. |
| J and K: no robot falls in the carry (85%) | **Wrong**, by one robot: none of J's 2,032 counted tries, one of K's 2,010. |

By this note's rules:

- **J and K are level: the reward for a level body is the recipe for a standing hold on two seeds, for boxes and for
  round items.** Four runs, tilt 0.6 to 0.9 degrees, held standing and level in 99.1 to 99.9% of tries.
- **The kept grabs stay the first seeds**, `grab_level_a` and `grab_round_level_a`: each is carried in more tries than
  its second seed (boxes by 7 and 4 points, round items by 1.5 and 2), though none of those gaps is larger than the
  12 to 14 points between the two seeds of the seated grab (0072), so the choice is a rule and not a finding.
  `grab_level_b` also has a leg over the rated torque on 13.5% of steps against 7.9%.
- The two seeds of the level grab are 4 to 7 points apart in the carry and those of the seated grab 12 to 14. Two pairs
  do not say what the spread is; a carry number of one seed is good to about 10 points either way.
- The second seeds stand at different heights (76 and 91 mm against 80 and 77): the reward pays any height over the
  line and a level body, not one stance.
- On all four level grabs: the stiffer item contact adds 19 to 26 points, the turns lose the round items (0 to 5%
  kept on the default contact), the 16 mm cube is the box most often lost, and on the stiffer contact an item within
  6 mm of the grip point at the hand-over is kept in 77 to 98% of tries.

These were the last runs of the session. The GPU stood idle from 18:36 UTC: I had told the queue nothing may start
that ends after 19:30 and had planned on the runs ending at about 18:55.
