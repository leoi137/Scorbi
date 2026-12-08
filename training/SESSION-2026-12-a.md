# Training session 2026-12-a: what Scorbi learned, what failed, and where everything is

Scorbi v0.8, simulated only. One rented RTX 5060 Ti (vast.ai instance 64350780), Isaac Lab 3.0.0 on Newton, from
6 December 2026 10:00 UTC. This page is the summary; every number in it comes from a numbered note in
[`research/`](research/), which is the record. Notes 0036 to 0073 are this session's.

**State of this page:** final, written 8 December 2026 at 19:20 UTC, 57.3 of 58 GPU hours, when the last run had
been tested. Nothing is running.

Nothing here is a product claim. The robot has not been built. Every result is on a flat, hard floor unless it says
otherwise, with motors that give the model's 1.18 N m (three times the servo's rated 0.36 N m).

## What the robot can do in simulation after this session

| Skill | Kept run and checkpoint | sha256 starts | Tested result | Not shown |
|---|---|---|---|---|
| Walk on house ground | `2026-12-07_03-25-59_rough_keep_plain_a`, 4,000 | `8cbe768e378fbafe` | 0.36 mph on the house tiles; loses no command on flat ground under either contact model; 0.62 falls a robot-minute (0046) | Steps up are crossed at 0.41 of flat speed; feet swing only 10 mm high (0041) |
| Grab, boxes | `2026-12-08_15-21-11_grab_level_a`, 1,500 | `956220b0c5f1d236` | Eight boxes, 16 to 30 mm, 4 to 50 g, on contacts that resist a twist: picked up in 99.9% of tries, held for 2 s in 99.7%, **held standing and level** for 2 s in 99.7%, the body 80 mm over the floor and 0.8 degrees from level (0072) | A leg is over the servo's rated torque on 8% of steps. Stands tall, not in the walk's stance. The second seed, `grab_level_b` (`b33c3fdfcdee5c54`), holds standing and level in 99.9% (0073). Built on `grab_rate_low_grip_a` 1,500 (`2dd36cb37d684077`), which lies on its belly (0066). Before it: `grab_seat_a` (`8897c9c040e2fcde`), which holds as often and leans 20 degrees |
| Grab, round items | `2026-12-08_15-21-12_grab_round_level_a`, 1,500 | `2a0f67bad89fd4a1` | Balls, AA and AAA batteries, glue stick, lip balm, crayon, on contacts that resist a twist: held for 2 s in 99.1% of tries, **held standing and level** in 99.1%, 0.9 degrees from level, fell in 0.6% (0072) | A second network: it is not the box grab. Drops and takes again in 9% of tries. The second seed, `grab_round_level_b` (`5179e98db20b235b`), holds standing and level in 99.4% (0073). Built on `grab_round_a` 1,500 (`fedd93be77a85286`). Before it: `grab_round_seat_a` (`2d9646e2b4df8684`), which leans 17 degrees |
| Get up | `2026-12-08_10-23-50_getup_self_a`, 1,500 | `bcc046a321be3d44` | Trained with its own parts colliding. From its back 531 of 532, from its side 168 of 169, standing 0.58 s after it may move (0065) | It reaches 98% of the model's torque limit for a moment. Flat hard floor only. One seed: the same recipe without self-collision gave 100% with seed 1 (`getup_rated_a`, `776e24f00839745b`) and 29% from the back with seed 2 |
| Jump | not reached | | | |
| Carry and put down (a test, nothing trained) | the walk above on the legs; the arm and claw by script | | With a 25 mm cube put in the claw and contacts that resist a twist: all 1,024 robots walk, turn, stop and put it down over 10 s on eight commands (0067) | Over 30 s the cube drifts out of the claw, cause not found (0067) |
| Grab, then carry, then put down (a test) | the grabs and the walk above, switched by the test | | Nobody falls, and the walk does 0.89 to 1.03 of what it is told. The item is kept through the hand-over and 10 s of walking and turning: boxes in 59% of tries, round items in 35%; with a stiffer item contact 78% and 60% (0072); the second seeds 52% and 33%, and 74% and 58% (0073). With the earlier lying grab the walk stood the body up in every try (0069) | The arm's move is a script. One network does not do both. The turns lose most. Two seeds of one grab are 4 to 14 points apart in this number |

Earlier checkpoints that later ones were built on, all in Drive: `grab_prod_a` 3,000 (`3bca5e98038d4a57`, one 25 mm
cube, held still in 96.5%), `grab_items_a` 750 (`a15afca9b369f654`, the eight boxes without a speed limit),
`grab_rate_b` 1,500 (`19fd7d93220c6151`, the first slow pick-up).

**Where the files are.** Google Drive, folder `Autonomous-Robotics/runs/`: `walk/`, `grab/` and `getup/`, one folder
a run, named as above. Each holds the checkpoints (`scorbi/ckpt_<updates>.pt`), the test results (`scorbi/grab/` or
`scorbi/getup/` `test_*.json`), 64 recorded tries (`test_last/poses.npz` and `episodes.json`, which `render.py` turns
into a clip), the logs and the task's settings. All 71 runs of this session (16 walk, 49 grab, 6 get-up; 68
finished and 3 stopped by hand: `grab_hold_b`, `grab_gentle_scratch_a`, `getup_b`), 5,951 files, 12.5 GB, every file's
checksum compared after the copy. The tests that belong to no one run are in `runs/tests-2026-12-a/`: `hand/` (each
grab handed to the walk: `<grab>.grab.json`, `<grab>.carry.json`, `<grab>.carry_stiff.json`, the state at the
hand-over, and 64 recorded tries of each part in `<grab>_grab`, `<grab>_carry`, `<grab>_carry_stiff`), `carry/` (0067's
carry tests), `twist/`, `items/`, `round_untrained/` and `getup_rated_a_self/`; 349 files, 0.4 GB. To build on a checkpoint: `SCORBI_START_FROM=<run>/scorbi/ckpt_<n>.pt` (see "How to pick
this up").

## What the tests measure

- **Walk** (`check_terrain.py`, `evaluate.py`): speed on each kind of house tile as a share of the same test's
  flat-tile speed, falls a robot-minute, and 23 commands by 32 seeds on a plane.
- **Grab** (`check_grab.py`, 1,024 robots, 10 s, the item where the task puts it):
  - *picked up*: the item 30 mm off the floor within 40 mm of the point between the fingers;
  - *held for 2 s*: that, unbroken for 2 s;
  - *held slow for 2 s*: and the item slower than 0.1 m/s;
  - *held still for 2 s*: and the item within 20 mm of the grip point. This line was set for a 25 mm cube; a flat or
    tall box fails it by where it sits in the claw (0061), so it reads low for other shapes;
  - *held standing for 2 s*: held with the body at 85% of its standing height or more (0066);
  - with the item's friction at 0.8 for a bare PETG finger; the default draws 0.8 to 1.5 (a soft tip).
- **Get up** (`check_getup.py`, 1,024 robots): let go in the air turned any way, the motors hold its pose for 1 s so
  that it lies, then 8 s for the policy. *Stood up*: standing for an unbroken second. Given by how it lay.
- A second test of the same checkpoint can differ by 4 points of "held still" (0066). Differences smaller than that
  between two runs mean nothing.

## What was learned

### The simulator

1. **Ground that is not a plane needs Newton's own contacts** (`use_mujoco_contacts=False`). With MuJoCo-Warp's
   contacts the ground is not true to its shape. It costs four times the time (0037).
2. **In the walk's simulator a pinched item slides out of the claw.** The friction cone decides it: elliptic with
   `impratio` 100 holds, pyramidal never does. The grab tasks use it; the walk's do not (0046).
3. **Every world must hold the same kinds of shape.** Boxes and round items cannot be handed out among the robots of
   one run (`SolverMuJoCo requires homogeneous worlds`). Round items are capsules; a capsule with no straight part is a
   ball (0064).
4. **The robot's own parts pass through each other unless `self_collision_enabled=True`.** Turned on, the pairs of
   shapes that may touch go from 304 to 2,720. The kept get-up does not need a leg to pass through the body (0065).
5. **The simulator's joint limits give way** under full torque, and it does not hold a joint to the servo's speed.
   Targets are clamped to the range in the action, and speed over the servo's is priced or capped (0024, 0044, 0056).

### The walk

6. Starting from the flat walk gains a fifth on house ground in 500 updates and then stops (0038). Two seeds differ
   by 0.003 (0040).
7. The feet swing 10 mm high, and that limits what it crosses (0041). A cost on feet that move low over the ground
   gets over 16 mm ridges twice as fast as more updates do, and falls more and walks off course at slow commands; it
   is not kept (0042, 0046).
8. 6,000 more updates of the unchanged task gain nothing (0046).

### The grab

9. **Grab from nothing fails.** The first probe lifted the cube by moving faster than a servo can (0044). Inside the
   servo's limits every probe left it on the floor (0045, 0046) until half the tries started with the cube already in
   the open claw; from there it learned to pick up off the floor (0047, 0048). Later runs start from an
   earlier checkpoint with the action noise set back to 0.2.
10. **A reward can pay the wrong thing.** The first squeeze reward paid an open claw (0047); the first "held" paid a
    cube being juggled (0044); a lift could be earned by tipping the cube (0045).
11. **The hold shook because the arm's targets flipped on every control step.** A low-pass on the targets (0.3) or a
    cost on their movement each gives a still hold in 98% of tries; both together add nothing (0051, 0052).
12. **Sight.** Trained with the item's place seen 10 mm off, it holds in 94% (0052). Wrong sight costs about 9 points
    against right sight (0060). While the claw is around the item the camera cannot see it: telling the policy "it is
    at the grip point" holds as often as seeing it (5 points less on bare plastic); freezing the last sighting costs
    7 points (0060, 0061, 0063).
13. **Items of several sizes:** trained on one cube it holds eight boxes in 79% and the smallest in a third; trained on
    the eight, 85% (0053, 0055). Soft tips matter for small items: the 16 mm box is held twice as often at friction 1.5
    as at 0.8 (0055).
14. **A slow pick-up cannot be bought with a cost on the body's motion**: the robot then picks up nothing. A cap on how
    fast a target may move (3 rad/s) halves the lunge, keeps every joint under the servo's speed, and costs 8 points
    that more updates partly bring back (0055, 0056, 0059).
15. **Why holds ended:** the claw did not open. The policy swung the held item up until the elbow was at the end of its
    range, 100 mm over the floor, and the item left the shut claw on that swing. A cost on carrying higher than 60 mm
    halved the item's motion and kept the small box (0057, 0060, 0061).
16. **Round items come in one 45-minute run**, and the boxes are lost with them (finding 3 is why they cannot be
    trained together yet) (0064, 0065).
17. **While it holds, the robot lies on its belly.** Nothing paid for standing once the item was up, and the cost of
    finding 15 is paid partly by lowering the body. No try of 1,024 holds for 2 s standing. This blocks "grab, then
    walk while holding" and is what the session's last hours are for (0066).

### The get-up

18. **A test can pass without the skill.** The first get-up scored 100% by turning over while it fell; no robot ever
    lay on the floor. With the robot made to lie first, zero actions raise none of 532 from the back, and the trained
    policy raises all of them (0061, 0062, 0063).
19. With a cost on torque over the servo's rating it takes 0.86 s in place of 0.38 s and stays inside the servo's
    speed, and still touches the torque limit (0065).

### The carry and the hand-over (8 December, 0067 to 0070)

20. **Every item of this session was pinched on contacts that cannot resist a twist.** With the simulator's three
    contact dimensions two fingers hold a cube like an axle: the kept walk turned it up to 160 degrees in a shut claw
    and had it out in 2 to 8 s, whatever the squeeze. With a fourth (`mjc:condim` 4 on the item, torsional friction)
    it turns 2 degrees and is carried. The kept grabs hold as well on the four as on the three (0068).
21. **Carrying a held item is not a walking problem at these weights.** The walk does 0.89 to 1.04 of what it is told
    with a cube in the claw, arm down or up, and falls only by treading on a cube it dropped (0067).
22. **The walk stands up from the grab's belly-down hold,** 2,001 tries of 2,001, though it never started a training
    try lying (0069).
23. **What loses the item on the way is where the grab holds it.** Held within 6 mm of the grip point: 69% carried;
    16 mm or more off: 30%. A harder squeeze at the hand-over loses more (0069). `grab_seat_a` trains for the seat
    (0070).
24. **A pinched item drifts about 1 to 1.5 mm for each second of walking** and not at all standing. Nine rounds of
    tests ruled out the squeeze, the item's width, the hand's angle, the friction stiffness and the time step; a
    stiffer contact slows it. The cause is not found (0067).

25. **For boxes the reward for standing works only on contacts that resist a twist; for round items it works on
    both.** Boxes, the same task, parent, seed and updates: held standing in 10% of tries on the old contacts and in
    99.6% on the new. Round items: 97.8% and 97.2% (0066, 0068). Why they differ was not looked at.
26. **"Standing" by the test was height, and the first standing grabs lean** 17 to 20 degrees while they hold (0070,
    0072). **A reward for a level body while holding mends it at no cost to the hold:** 6 a second, times the body's
    height so that lying level earns nothing. Tilt 0.8 and 0.9 degrees, held standing and level for 2 s in 99.7% of
    tries (boxes) and 99.1% (round items), and on a second seed of each in 99.9% and 99.4% (0072, 0073).
27. **Training the grab on the stiffer item contact buys nothing for the carry** (76.8% against 77.5%): the contact
    matters while walking, not while learning to grab (0071).
28. **A grab's hold repeats on a second seed; how often its item is then carried does not.** `grab_seat_a` and
    `grab_seat_b` both hold in 99.9 to 100% of tries, and the walk keeps their items in 53% and 40% (stiffer contact
    78% and 65%); the two seeds of the level grab are 4 to 7 points apart. Carry numbers that compare two grabs by
    less than about 13 points do not rank them (0072, 0073).
29. **What repeats in the carry on every grab and seed:** the stiffer item contact adds 19 to 27 points; the turns
    lose most, and on the default contact nearly every round item (0 to 5% kept by the level grabs); the 16 mm cube
    is the box most often lost; on the stiffer contact an item within 6 mm of the grip point at the hand-over is kept
    in 77 to 98% of tries by the level grabs and beyond 16 mm in 36 to 48% (0070 to 0073).

## Mistakes I made, and what catches them now

- Called a hold "standing" from a height alone and told the owner the belly-down hold was mended before I had looked
  at a clip of it: it leans 20 degrees. The test now measures the tilt (0072).

- Three confident readings of why the walk loses a held cube, each wrong when tested: the solver's friction
  stiffness, the cube's weight, the fingers' wedge. The recorded tries had the answer to the first (the cube turns)
  before I guessed (0067).
- A mean over recorded tries that included tries whose item was already on the floor gave "the grab pinches past the
  fingertips". It does not. Means over poses are now taken over the tries that still hold (0069).

- Read the item's numbers and not the clip: the belly-down hold is visible in the grab clips I sent on 8 December,
  and the owner saw it first (0066). The test now measures the body while it holds.
- Queued a longer get-up run before reading the first one, which was not a get-up; 7 minutes of GPU (0061).
- The first get-up task let the robot go with parts inside the floor, gave the policy the motors while it fell, and
  read "how it lay" after the policy had acted (0061).
- A pass line (20 mm) set for one cube was kept for boxes of other sizes, and hid a real gain for a day (0061).
- Named what a new cost could not be paid by, and missed the cheapest way to pay it (0060, 0066).
- A self-overlap check that found nothing, legs folded into the body included, until it was tried on a pose that
  must overlap (0061). A check is now first run on a case where the answer is known.
- The GPU stood idle at least three times, for 10 to 37 minutes, when a queue ended before a check-in (0063, 0065),
  and for the session's last hour and a half: the last two runs ended 25 minutes sooner than I planned and nothing
  that ends by 19:30 UTC could follow them (0073).
- Wrote "the reward for standing needs contacts that resist a twist" from the boxes alone; the round items stand
  without them (0068, corrections).
- Copied the six test folders to Drive into one folder, where ten files of the same name met. Copied again, one
  folder each, every file verified, and the first copy moved to the Drive trash. A copy's first file path is now
  read before the rest is sent.

## Not known

- Whether a real HD-1910 gives the torque these policies use for moments: every grab has a leg at the model's limit at
  some time, and the get-up reaches 97% of it.
- Why the robot falls with a ping-pong ball in one try of eight.
- What moves a pinched item along the fingers while the robot walks, and whether a real claw does the same. A cube
  and a ruler on the built robot answer it in five minutes.
- Whether torsional friction of 5 mm (Newton's default) is right for Scorbi's fingers. It stands for a contact patch
  of about that radius: fair for a box on a soft tip, generous for a pen on hard plastic.
- Why the get-up's recipe gives 100% from the back with one seed and 29% with another (0065).
- Anything on carpet, rugs or thresholds for the grab and the get-up. Soft items (a sock, a cable) cannot be
  simulated here.
- How the camera's real error compares with the 10 mm trained for. The camera is not part of this training.

## What the next session starts with

1. **One network for the carry.** Now the grab's network holds, a test switches the legs to the walk's network and a
   script moves the arm. The item is lost in the hand-over (4 to 8% of tries) and in the turns. A task that starts
   from a level hold (the saved states of the hand-over test) and is told to walk and turn, with the arm and claw the
   policy's own, and a reward for the item staying at the grip point.
2. **The item seated at the grip point.** It decides the carry more than anything else measured (within 6 mm: 77 to
   98% kept on the stiffer contact; beyond 16 mm: 36 to 48%). The seat reward gets the mean to 9 mm for boxes and
   12 mm for round items.
3. **The real claw, as soon as the robot is built:** a cube and a ruler say whether a pinched item creeps along the
   fingers as it does here (0067), and whether a held box resists a twist as the 4-dimension contact says. Every
   carry number above depends on those two.
4. **Seeds.** Two seeds of one recipe differ by up to 14 points in the carry, and the get-up's recipe gave 100% and
   29%. A result that decides what is kept gets three seeds.
5. A scene with one item of each kind in every world, so that one grab network does boxes and round items.
6. The grab from further away: the walk brings the robot to the item and the grab takes over (the plan's end-to-end
   test, not started).
7. The first measurements of the real motors (torque for short moments, speed under load), and the policies trained
   again inside them: the level grabs have a leg over the rated torque on 8 to 14% of steps.
8. Jump, and the get-up from a drop off a stair or a couch. Carpet, rugs and thresholds for the grab and the get-up.

## How to pick this up

- Code: this folder. Tasks are registered in `scorbi_lab/__init__.py`, one line each with what it changes; the grab
  is `scorbi_lab/grab.py`, the get-up `scorbi_lab/getup.py`, the house ground `scorbi_lab/rough.py`.
- On a machine with Isaac Lab 3.0.0, from the Isaac Lab folder, with `PYTHONPATH=<this repo>/training`:
  - train a grab from a checkpoint:
    `SCORBI_START_FROM=<run>/scorbi/ckpt_1500.pt SCORBI_START_NOISE=0.2 bash tools/run_grab.sh NAME TASK SEED UPDATES 'META JSON'`
    (it trains, tests and records 64 tries);
  - test: `python tools/check_grab.py --task TASK --run RUN --iteration last --out X.json [--contacts friction=0.8]`;
    `python tools/check_getup.py --task TASK --run RUN --iteration last --out X.json`;
  - a get-up: `bash tools/run_getup.sh NAME TASK SEED UPDATES 'META JSON'`.
- A clip from recorded tries, on any machine with MuJoCo:
  `python tools/render.py <run>/scorbi/grab/test_last --episode N --camera claw --look isaaclab --out clip.mp4`.
- Copy a run to Drive and check it: `tools/drive_sync.py` (the Drive token stays off the GPU machine).
- The record's rules are in [`research/README.md`](research/README.md): predictions before a run, results after,
  one change a probe, corrections in a dated section.
