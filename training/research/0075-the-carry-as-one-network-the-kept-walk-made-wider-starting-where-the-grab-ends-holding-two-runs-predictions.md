# 0075 · The carry as one network: the kept walk made wider, starting where the grab ends holding; two runs; predictions

10 December 2026, 11:30 UTC. Instance 64350780. GPU hours of session 2026-12-b: 1.4 of 42. The two runs of 0074 are
at update 300 of 1,500.

## Why

The carry is three parts joined by a test (0069): the grab's network holds, the walk's network takes the legs, a
script moves the arm. Boxes were kept for 10 s in 59% of tries (78% on stiffer contacts), round items in 35% (60%).
The website needs one thing that holds, walks, turns and sidesteps on command.

## What is new: `scorbi_lab/carrynet.py`, task `Scorbi-Carry-Net`

- **One policy, 15 joints.** The legs are the walk's action term. The arm and the claw are a second term: targets =
  where they were when the try started, the claw 0.11 rad further shut (the hand-over test's squeeze), plus
  0.25 x action, low-passed (0.3) and no faster than 3 rad/s, as the grab's.
- **It starts as the kept walk** (`rough_keep_plain_a` at 4,000). The policy's inputs are the walk's 51, then the
  arm's 3 last actions and the claw's effort: 55. `train.py` (SCORBI_START_APPEND=1) carries the walk's weights
  over and gives the new inputs and the 3 new actions zeros, so at update 0 the legs walk as the kept walk and the
  arm holds still. The critic keeps the walk's first 55 inputs (SCORBI_START_CRITIC_SHARED=55): the walk's view of
  the ground reads 0 on a flat floor. Checked in a 6-update run: inputs 51 to 55, actions 12 to 15.
- **A try starts where a grab's test ended holding** (`reset_from_bank`): each robot gets a state of its own item
  from `grab_level_a.state.npz` (126 to 128 held states for each of the eight boxes).
- **Rewards:** the walk's, and 1.5 a second for the item kept (within 40 mm of the grip point, 20 mm up), 1.5 for it
  seated at the grip point, the grab's costs on a squeeze over the rated torque and on arm targets that flip.
  **A try ends when the item is lost** (60 mm from the grip point, or under 12 mm up).
- Contacts: elliptic cone, impratio 100, a twist-resisting fourth dimension and a 0.01 s time constant on the items.

No drop yet: a flag input can be appended later the same way.

## Two runs, each starting when one of 0074's ends

- **C. `carry_net_a`:** `Scorbi-Carry-Net`, 1,500 updates, seed 1, noise 0.2.
- **D.** If `grab_site_a` holds every one of its 16 items in 16 tries or more of 64: `carry_site_a`,
  `Scorbi-Carry-Net-Site` on that grab's held states, the same otherwise. If not: `carry_net_b`, C with seed 2.

| Prediction | How sure |
|---|---|
| C: over the last 100 updates, more tries end at 20 s than by a lost item (with the training's noise on). | 55% |
| C: the walk's tracking reward a second at the end is 80% or more of its value at update 10 (it does not park to keep the item). | 60% |
| C: the claw's cost stays under a tenth of the kept reward (no squeeze over the rated torque). | 60% |

**What would count as wrong.** The share of lost items does not fall in 1,500 updates: the wider walk does not
learn to carry from here. Then the kept walk stays on the legs untrained, and a small policy for the arm alone is
trained under it (the plan's fallback). The carry's own test, with the eight commands of 0067, is written while
these train.
