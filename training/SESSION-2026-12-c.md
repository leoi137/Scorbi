# Training session 2026-12-c: a sit, a blind grab and a walk-up for the robot that is being built

Scorbi v0.8, simulated only. One rented RTX 5060 Ti (vast.ai instance 64350780), Isaac Lab on Newton, from
17 December 2026 07:44 UTC. This page is the summary; every number in it comes from a numbered note in
[`research/`](research/), which is the record. Notes 0107 to 0114 are this session's; 0108 holds the results of every
wave, 0110 the walk-up.

**State of this page:** finished 18 December 2026 at 01:00 UTC. The last wave ended at 00:05 UTC with the instance on
for 16.3 hours of the 30 allowed; nothing was queued after it and the GPU has been idle since.

Nothing here is a product claim. The robot has not been built. No servo has been measured and the build has not
been weighed: every "off-model robot" is a guess at ranges (1.20 to 1.60 kg; servo gain 0.6 to 1.25, damping 0.75 to
1.6 and torque limit 0.6 to 1.2 of the model's; a gyro off by up to 0.1 rad/s and a tilt off by up to 1.7 degrees for
a whole try; joint readings 0.02 s late in half the tries).

## What is kept

Checkpoints are on the GPU under `/workspace/isaaclab/logs/rsl_rl/scorbi_flat/<run>/scorbi/` and, verified, on
Drive under `Autonomous-Robotics/runs/<walk|sit|grab>/<run>/`. Nothing of this session is on the website.

| Skill | Run, checkpoint | Why |
|---|---|---|
| Walk | walk C, unchanged: `2026-12-11_20-30-41_flat_rest2_site_crawl2_calm_exact_b` at 1,000 | It does not fall on any of 736 off-model robots. No run of this session beat it by more than one seed differs from the next. |
| Sit and stand | `2026-12-17_09-00-05_sit_close_held_a` at 1,000 | Stands 99.8 to 100% of the time with the claw held open by an item; the live sit is down again within the phase. Two seeds agree. On off-model robots it stands 99.2% at the first stand and 100% after. |
| Grab, the camera does not see it | `2026-12-17_20-21-54_grab_site_blind_reach_real_d` at 1,000 | Walk up by a simulated camera, then grab blind: picks up 92% after the model robot's walk-up, 96% after the off-model robots', 89% with an off-model robot grabbing too. Two repeats (another seed, another parent) have 87 and 88% there; `2026-12-17_23-23-52_grab_site_blind_reach_real_e` at 1,000 is as good and drops least. |
| Grab, the camera sees it | `2026-12-17_16-22-37_grab_site_blind_wide_b2` at 1,000 | The one grab that works both ways: 94% with sight on every step, 96% blind with the place up to 30 mm off. On an off-model robot it holds 75% to the end. |

The blind grab's lineage: `grab_site_b` (the website's) at 1,500, then 1,500 updates told only where the item was
when the try began (seed 3), then 1,000 each with the place up to 50 mm off, with the item where the walk-up leaves
it, and on off-model robots.

## What was learned

1. **The camera cannot see the grab** (0106, 0107). The lens is level and sees no floor nearer than 230 mm; the claw
   takes an item 70 to 220 mm ahead of the body's origin. The website's grab, told the item's place on every step,
   picks up 22% when that place stops updating, even when it is exactly right.
2. **A grab trained blind works, and it is a different network.** One step of blind training gives 82 to 92% by seed.
   Each further step (wider error, the item further off, off-model robots) helped, and after them the blind grab no
   longer works with sight (26 to 53%).
3. **Training on is itself a change.** Every run needs a control that trains on in the parent's task. 1,000 more
   updates lost walk C 47 of its slow commands, made one grab drop four times as often, and made another the best of
   its wave. Three predictions that took one seed's result for the method's were wrong.
4. **The walk-up** (0110; `tools/check_approach.py`, no training). Taking the model's numbers the robot stops 64 mm
   short and the item is in the claw's reach in 1 try of 100. Walk C carries the body at 62 mm, not the stance's
   73.5, so the lens is 93 mm up, not 105; and at a crawl it goes 1.23 m for each metre it asks for. With those two
   numbers the model robot is within 30 mm every time. A perfect detector hardly helps: what is left is the blind
   last 2 to 3 s on a robot that is not the model (95% within 37 mm ahead, 35 mm to the side).
5. **The hand-off is not a fault.** The grab starts as well from the pose the walk stops in as from its own.
6. **Off-model robots pick the item up and then drop it** (0113). Grabs trained on the model robot hold 67 to 80%
   to the end on such robots; 1,000 updates on them bring three runs to 89 to 90%. **The drops go with joint
   readings that arrive 0.02 s late (53% of those tries drop, 5% of the on-time ones) and not with the claw's
   strength, the legs' or the body's mass** (0114, scored in 0108).
7. **The walk is already tolerant; what it loses is speed.** On off-model robots it passes 669 of 736 tries without
   a fall, short at 0.7 to 0.8 mph and at standing still.

## What the build needs

- **Two numbers measured on each robot**: the lens's height over the floor while it walks, and metres walked per
  metre asked at a crawl. A ruler and a tape.
- **A servo on a bench**: torque and speed under load. It decides whether the walk needs retraining at all, and
  replaces the guessed ranges.
- **How late the servo bus reads positions**, measured on the board. It is what the hold depends on; a stronger
  claw servo would not help it.
- **The robot's weight**, and photos of real floors from the lens's height for the detector (0106).
- The camera can stay level. Tilted down to see the grab it would be worth a few points of pick-up at most.

## Mistakes I made, and what catches them now

- The first three walk-up runs had no predictions written first (said in 0110). The rule stands: the note before
  the run.
- "GPU hours used" in my reports until 20:20 UTC counted busy hours only. The instance is billed by the clock.
- The GPU sat idle 10 to 30 minutes after five of the six waves, about 2.3 hours in all: a check every 2.5 hours for
  waves of 2.0 to 2.4. A queue should carry its own next wave where the choice does not depend on the results.
- Two copies to Drive reported "0 mismatched" and were incomplete. `verify_run.py` caught both; only its COMPLETE
  counts.

## Not known

- Everything about the real servos, the real camera on real floors, and the detector's speed on the board.
- The item is a point during the walk-up: a foot can pass through it. The arm is held still during the walk.
- Which robot is told the grip point in place of the remembered place is decided by the true distance to the item.
- A delay between policy and servos, foot grip and zero offsets are not in the grab's off-model robots.
- The carry (walking with the item) was not touched: it has met neither the blind grab's hold nor an off-model robot.

## The last wave

22:50 to 00:05 UTC (0114; results in 0108's last section). Seven of its eight predictions were right.

- **The off-model grab repeats.** Three runs hold 89, 89 and 90% to the end on off-model robots, and the whole
  chain with both halves off-model picks up 87 to 89% and holds 82 to 86%. The keeper stays `reach_real_d`.
- **Which robots drop: the ones whose joint readings come late.** Not the weak claw, the weak legs or the heavy
  body. The one prediction that was wrong said the claw.
- **The kept sit needs nothing**: 99.2% and up on off-model robots without ever having met one.

## How to pick this up

Branch `session-2026-12-c` of leoi137/Scorbi. Tasks: `scorbi_lab/real.py` (off-model robots for walk, grab and
sit), `grab.py` from `Scorbi-Grab-Site-Blind` on, `sit.py` `Scorbi-Sit-Tidy-Close-Held`. Tests: `evaluate.py
--as_trained`, `check_grab.py --contacts sight=a/s/u`, `--from_approach`, `--by_robot`, `check_sit.py --claw_stop`,
`check_approach.py`. The queue scripts of each wave are `q_c1.sh` to `q_c7.sh` in the training orb's backup folder.
