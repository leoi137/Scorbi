#!/usr/bin/env python3
"""The carry's test (research 0067): with an item in the claw, does a trained walk still walk and turn, and is the item kept?

    python check_carry.py --run <walk run> --iteration 4000 --out carry.json
        [--item held|away] [--claw -0.05] [--shoulder 1.6 --elbow -1.8] [--friction 0.8] [--impratio 1000] [--condim 4] [--multiccd] [--size 0.02] [--dt 0.0025] [--solref 0.01] [--record_dir DIR]

Every robot starts standing with a 25 mm cube between its fingers, the arm pointing straight down in front of the
body (the task `Scorbi-Carry`). The walk's network drives the 12 leg joints from its mean action; the arm and the
claw are held by script at fixed targets. A try has four parts:

  settle   1.5 s told to stand. As in the hand test (research 0046): the claw is open, the cube is put at the point
           between the fingers and kept there from 0.5 s to 1.0 s, and the claw shuts on it from 0.7 s
  carry    --seconds told one of eight commands, the same for the whole part (an eighth of the robots each)
  stop     1 s told to stand
  drop     2 s told to stand, with the claw's target at open

What is measured, for all and by command:

  kept           the cube was in the claw (within 40 mm of the point between the fingers and 20 mm or more over the
                 floor) at every step from when it was let go (1.0 s) to the end of the carry
  kept to stop   and through the stop
  in the claw    at the end of the carry the cube is within 40 mm of the grip point, however low (a carry pose that
                 dips the cube under 20 mm counts as lost above and is told apart by this)
  put down       2 s after the claw was told to open, the cube's middle is under 20 mm over the floor (it is 12.5 mm
                 lying flat; it may lean on a finger) and slower than 0.05 m/s
  fell           the task's own fall (the body touches the floor or tips past 60 degrees), at any time
  speed          what the body did over the last --seconds minus 2 of the carry, as a share of what it was told, along
                 the command (forward, sideways or turning)

--from_state FILE (with --task Scorbi-Carry-Items or Scorbi-Carry-Round) is the hand-over test (research 0069). Nothing
is put in the claw. Every robot and its item start where a grab's test left them (check_grab.py --save_state), moving
as they moved; only robots that held their item then are counted. In the settle the walk's network takes the legs
from the grab's last pose, the arm goes to the carry pose in --arm_seconds, and the claw's target is 0.11 rad past
where the claw was. Touching the floor with the body is no fall in this test (a grab may end lying): a fall is tipping
past 60 degrees, and the result says how high the body is when the command starts and how much of the carry it
spends under 50 mm. An item counts as on the floor with its middle under the middle one of its three half-widths plus 7.5 mm (20 mm for
the 25 mm cube, as in the cube's tests). The boxes have the friction they are made with, 0.8, the lowest the grab
draws.

--item away is the control: the cube lies 30 m off and the claw shuts on nothing. It gives what the walk does in this
simulator with the arm in this pose and no load.

Writes one JSON object and prints it after the word RESULT. --record_dir keeps the poses of --record robots, spread
over the commands, and of their cubes, for render.py.
"""
import argparse
import contextlib
import json
import os
import sys

import warp as wp

wp.config.enable_backward = False

import numpy as np  # noqa: E402
import torch  # noqa: E402

from isaaclab.app import add_launcher_args, launch_simulation  # noqa: E402

import isaaclab_tasks  # noqa: E402,F401
from isaaclab.managers import SceneEntityCfg  # noqa: E402
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper  # noqa: E402
from isaaclab_tasks.utils import resolve_task_config, setup_preset_cli  # noqa: E402

import scorbi_lab  # noqa: E402,F401
from scorbi_lab import grab  # noqa: E402
from scorbi_lab.robot import ARM_JOINTS, JOINTS, LEG_JOINTS, MOTOR  # noqa: E402

RATED = 0.36  # N m: the servo's rated torque; its limit in the simulator is MOTOR["effort"]
COMMANDS = [  # name, forward m/s, sideways m/s, turning rad/s
    ("stand", 0.0, 0.0, 0.0),
    ("forward 0.36 mph", 0.16, 0.0, 0.0),
    ("forward 0.7 mph", 0.31, 0.0, 0.0),
    ("backward 0.36 mph", -0.16, 0.0, 0.0),
    ("sideways 0.34 mph", 0.0, 0.15, 0.0),
    ("turn left 1 rad/s", 0.0, 0.0, 1.0),
    ("turn right 1 rad/s", 0.0, 0.0, -1.0),
    ("forward 0.36 mph and turn 0.8 rad/s", 0.16, 0.0, 0.8),
]

parser = argparse.ArgumentParser()
parser.add_argument("--task", default="Scorbi-Carry")
parser.add_argument("--run", required=True, help="a walk run's folder")
parser.add_argument("--iteration", default="last")
parser.add_argument("--seconds", type=float, default=10.0, help="how long the carry lasts")
parser.add_argument("--num_envs", type=int, default=1024)
parser.add_argument("--item", default="held", choices=["held", "away"])
parser.add_argument("--claw", type=float, default=-0.05, help="the claw's target while carrying [rad]. It touches a 25 mm cube at about 0.06; in the hand test each 0.07 rad under that pushed 0.1 N m harder (research 0046), so -0.05 is about 0.17 N m, half the rated torque")
parser.add_argument("--shoulder", type=float, default=grab.IN_HAND["arm_shoulder"])
parser.add_argument("--elbow", type=float, default=grab.IN_HAND["arm_elbow"])
parser.add_argument("--friction", type=float, default=None, help="the cube's friction in place of the task's 1.5")
parser.add_argument("--out", required=True)
parser.add_argument("--impratio", type=float, default=None, help="the simulator's friction-to-normal stiffness ratio; the task's is 100")
parser.add_argument("--condim", type=int, default=None, choices=[4, 6], help="the cube's contacts also resist twisting (4) and rolling (6); the task's have 3: sliding only")
parser.add_argument("--multiccd", action="store_true", help="several contact points where flat faces touch, in place of one")
parser.add_argument("--size", type=float, default=None, help="the cube's width [m]; the task's is 0.025. The fingers' faces are parallel on 0.023: on a wider cube they open towards the tips")
parser.add_argument("--dt", type=float, default=None, help="the simulator's time step [s]; the task's is 0.005. The control step stays 0.02 s")
parser.add_argument("--solref", type=float, default=None, help="the time constant of the cube's contacts [s] (mjc:solref, damping ratio 1): smaller is stiffer")
parser.add_argument("--from_state", default=None, help="start where a grab's test ended (check_grab.py --save_state), with --task Scorbi-Carry-Items or -Round: only robots that held their item then are counted")
parser.add_argument("--turn_scale", type=float, default=1.0, help="every turning command times this: 0.5 turns at 0.5 rad/s where the list says 1")
parser.add_argument("--squeeze", type=float, default=0.11, help="with --from_state: the claw's target is this far past where the claw was when the grab ended [rad]")
parser.add_argument("--arm_seconds", type=float, default=1.0, help="with --from_state: how long the arm takes from the grab's last pose to the carry pose")
parser.add_argument("--record_dir", default=None)
parser.add_argument("--record", type=int, default=64)
add_launcher_args(parser)
parser.set_defaults(device=None, visualizer=["newton_gl"])
args, hydra_args = setup_preset_cli(parser, sys.argv[1:])
sys.argv = [sys.argv[0]] + hydra_args
TASK = args.task
SETTLE, STOP, DROP = 75, 50, 100
PUT, SHUT, LET_GO = 25, 35, 50  # control steps, as the hand test's
HANDED = args.from_state is not None
if HANDED:
    LET_GO = 1  # nothing is put in the claw: the item is the robot's own from the first step
ARM_MOVE = max(1, int(round(args.arm_seconds / 0.02)))
CARRY = int(round(args.seconds / 0.02))
STEPS = SETTLE + CARRY + STOP + DROP

env_cfg, agent_cfg = resolve_task_config(TASK, "rsl_rl_cfg_entry_point")
env_cfg.scene.num_envs = args.num_envs
env_cfg.seed = 0
env_cfg.observations.policy.enable_corruption = False
env_cfg.events.reset_robot_joints.params["position_range"] = (0.0, 0.0)
for name, event in list(vars(env_cfg.events).items()):  # as evaluate.py: no random shoves and no randomised robot
    if getattr(event, "mode", None) in ("interval", "startup"):
        setattr(env_cfg.events, name, None)
action_cfg = env_cfg.actions.joint_pos  # nothing between the policy and the servos, and the arm is the test's
action_cfg.arm_poses, action_cfg.handoff_every_s, action_cfg.delay_steps, action_cfg.zero_offset = None, 0.0, 0, 0.0
env_cfg.commands.base_velocity.resampling_time_range = (1.0e6, 1.0e6)
env_cfg.commands.base_velocity.rel_standing_envs = 0.0
env_cfg.episode_length_s = 1000.0  # no time up inside a try
if HANDED:  # a grab may end lying on the floor: touching it is then no fall. A fall here is tipping past 60 degrees
    env_cfg.terminations.base_contact = None
if args.turn_scale != 1.0:
    COMMANDS = [(n + (f" (turning x {args.turn_scale:g})" if t else ""), f, w, t * args.turn_scale) for n, f, w, t in COMMANDS]
NET = hasattr(env_cfg.actions, "arm")  # a carry network (scorbi_lab/carrynet.py): the arm and the claw are the policy's, and nothing below moves them
if NET:
    assert HANDED, "a carry network starts where a grab's test ended: give --from_state"
    env_cfg.terminations.item_lost = None  # a lost item is counted below, and the try goes on
    env_cfg.events.from_bank = None  # every robot gets its own state below
if args.friction is not None:
    material = env_cfg.scene.item.spawn.physics_material
    material.static_friction = material.dynamic_friction = args.friction

if args.impratio is not None:
    env_cfg.sim.physics.solver_cfg.impratio = args.impratio

SIZE = grab.ITEM_SIZE if args.size is None else args.size
if hasattr(env_cfg.scene.item.spawn, "size"):  # the one cube; a task with the grab's items keeps theirs
    env_cfg.scene.item.spawn.size = (SIZE, SIZE, SIZE)
if args.condim is not None or args.solref is not None:
    from isaaclab_newton.sim.schemas import MujocoCollisionCfg

    contact = MujocoCollisionCfg(condim=args.condim, solref=None if args.solref is None else (args.solref, 1.0))
    for one in getattr(env_cfg.scene.item.spawn, "assets_cfg", [env_cfg.scene.item.spawn]):  # the one cube, or each of a task's items
        one.collision_props = [*one.collision_props, contact] if isinstance(one.collision_props, list) else [one.collision_props, contact]
if args.dt is not None:
    env_cfg.sim.dt = args.dt
    env_cfg.decimation = int(round(0.02 / args.dt))
    env_cfg.sim.render_interval = env_cfg.decimation
    env_cfg.scene.contact_forces.update_period = args.dt
if args.multiccd:
    env_cfg.sim.physics.solver_cfg.enable_multiccd = True

out = {"carry_network": NET, **{k: getattr(args, k) for k in ("task", "seconds", "num_envs", "item", "claw", "shoulder", "elbow", "friction", "impratio", "condim", "multiccd", "size", "dt", "solref", "arm_seconds", "squeeze")}}

if NET:  # the carry network's arm term sets these, not the arguments
    out.update(squeeze=env_cfg.actions.arm.squeeze, lift=env_cfg.actions.arm.lift, lift_seconds=getattr(env_cfg.actions.arm, "lift_s", 0.0), turn_scale=args.turn_scale)
with launch_simulation(env_cfg, args), contextlib.ExitStack() as cleanup:
    import gymnasium as gym
    from isaaclab_rl.entrypoints.backends.train_rsl_rl import check_rsl_rl_version, create_rsl_rl_runner, handle_deprecated_rsl_rl_cfg

    env = gym.make(TASK, cfg=env_cfg)
    cleanup.callback(env.close)
    env = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    u = env.unwrapped
    device = u.device
    robot, item = u.scene["robot"], u.scene["item"]
    d = robot.data
    N = u.num_envs
    origin = u.scene.env_origins.clone()

    run = os.path.abspath(args.run)
    saved = [c["iteration"] for c in json.load(open(os.path.join(run, "scorbi", "checkpoints.json")))]
    iteration = saved[-1] if args.iteration == "last" else int(args.iteration)
    agent_cfg = handle_deprecated_rsl_rl_cfg(agent_cfg, check_rsl_rl_version())
    runner = create_rsl_rl_runner(env, agent_cfg)
    runner.load(os.path.join(run, "scorbi", f"ckpt_{iteration}.pt"), load_cfg={"actor": True})  # the walk's critic may have other inputs
    policy = runner.get_inference_policy(device=device)
    out["run"], out["iteration"] = os.path.basename(run), iteration

    forearm = SceneEntityCfg("robot", body_names="forearm")
    forearm.resolve(u.scene)
    names = list(robot.joint_names)
    order = [names.index(j) for j in JOINTS]
    claw, legs = names.index("claw"), [names.index(j) for j in LEG_JOINTS]
    identity = d.default_root_pose.torch[0, 3:7].tolist()
    quat_order = "xyzw" if abs(identity[3]) > 0.5 else "wxyz"
    assert ARM_JOINTS == ["arm_shoulder", "arm_elbow", "claw"], ARM_JOINTS

    which = torch.arange(N, device=device) * len(COMMANDS) // N
    if HANDED:  # the grab's items are handed out in equal blocks of robots: every item gets every command
        which = torch.arange(N, device=device) % len(COMMANDS)
    table = torch.tensor([c[1:] for c in COMMANDS], device=device)[which]
    command = u.command_manager.get_term("base_velocity")
    arm_term = u.action_manager.get_term("joint_pos")
    carry_pose = torch.tensor([args.shoulder, args.elbow, args.claw], device=device)
    open_pose = torch.tensor([args.shoulder, args.elbow, grab.CLAW_OPEN], device=device)

    K = min(args.record, N) if args.record_dir else 0
    z = lambda *shape: torch.zeros(*shape, device=device)  # noqa: E731
    nan = lambda *shape: torch.full(shape, float("nan"), device=device)  # noqa: E731
    R = torch.arange(K, device=device) * (N // max(K, 1))
    if HANDED:
        R = R + torch.arange(K, device=device) % len(COMMANDS)  # recorded: every command for every item
    rec = {"root_pos": nan(STEPS + 1, K, 3), "root_quat": nan(STEPS + 1, K, 4), "joint_pos": nan(STEPS + 1, K, len(JOINTS)),
           "item_pos": nan(STEPS + 1, K, 3), "item_quat": nan(STEPS + 1, K, 4)}

    alive = torch.ones(N, dtype=torch.bool, device=device)
    counted = alive.clone()  # with --from_state: the robots that held their item when the grab's test ended
    low = torch.full((N,), 0.02, device=device)  # the item's middle under this counts as on the floor [m]: 7.5 mm over lying flat, 20 mm for the 25 mm cube
    start_arm = carry_pose[:2].expand(N, -1).clone()
    claw_target = carry_pose[2].expand(N).clone()
    handed = {}
    if HANDED:
        st = dict(np.load(args.from_state))
        assert list(st["joint_names"]) == names and str(st["quat_order"]) == quat_order and len(st["alive"]) == N, "the state is of another robot, order or number of robots"
        T_ = lambda k: torch.tensor(st[k], device=device)  # noqa: E731
        counted = T_("alive") & T_("held")
        half = grab.item_half(u)
        if "item_half" in st:
            assert half is not None and torch.allclose(half, T_("item_half").float(), atol=1e-4), "the robots do not have the items they had in the grab"
        ids = torch.nonzero(counted).squeeze(1)
        root, thing = T_("root_pose").float()[ids], T_("item_pose").float()[ids]
        root[:, :3] += origin[ids]
        thing[:, :3] += origin[ids]
        robot.write_root_link_pose_to_sim_index(root_pose=root, env_ids=ids)
        robot.write_root_com_velocity_to_sim_index(root_velocity=T_("root_vel").float()[ids], env_ids=ids)
        robot.write_joint_position_to_sim_index(position=T_("joint_pos").float()[ids], env_ids=ids)
        robot.write_joint_velocity_to_sim_index(velocity=T_("joint_vel").float()[ids], env_ids=ids)
        item.write_root_link_pose_to_sim_index(root_pose=thing, env_ids=ids)
        item.write_root_com_velocity_to_sim_index(root_velocity=T_("item_vel").float()[ids], env_ids=ids)
        joints_then = T_("joint_pos").float()
        arm_ids = [names.index(j) for j in ARM_JOINTS]
        start_arm = joints_then[:, arm_ids[:2]].clone()
        # the squeeze of the cube tests (0.11 rad past where the claw touches), from where each claw is on its own item
        claw_target = (joints_then[:, claw] - args.squeeze).clamp(min=float(d.joint_pos_limits.torch[0, claw, 0]))
        alive &= counted
        if half is not None:
            low = half.median(dim=1).values + 0.0075  # a rod lies on its side, a box on any face but seldom on its smallest
        handed = {"state": os.path.basename(args.from_state), "grab_task": str(st["task"]), "grab_run": str(st["run"]), "grab_iteration": int(st["iteration"]), "grab_seconds": float(st["seconds"]),
                  "robots_holding_at_the_hand_over": int(counted.sum()), "of": N, "body_over_floor_mm_then": round(float(T_("root_pose")[ids, 2].mean()) * 1000, 1)}
    fell = torch.zeros_like(alive)
    fell_at = torch.full((N,), -1.0, device=device)
    kept, kept_stop = alive.clone(), alive.clone()
    lost_at = torch.full((N,), -1.0, device=device)
    lost_low = torch.zeros_like(alive)  # counted as lost with the cube still within 40 mm of the grip point: carried under 20 mm
    carry_gap, carry_height, carry_low = z(N), z(N), torch.full((N,), 1.0, device=device)
    did = z(N, 3)  # the body's forward and sideways speed and its turning, summed over the measured part of the carry
    did_steps = z(N)
    base_sum, claw_sum, held_steps, carry_steps = z(N), z(N), z(N), z(N)
    kept_hand_over, base_at_go, legs_at_go, lying_steps, walk_steps = alive.clone(), z(N), z(N), z(N), z(N)
    gap_at_start = z(N)
    stance = d.default_joint_pos.torch[:, legs].clone()
    leg_over, leg_peak, lived = z(N), z(N), z(N)
    start_xy = d.root_link_pos_w.torch[:, :2].clone()

    def record(t: int) -> None:
        if K:
            a = alive[R]
            rec["root_pos"][t, a] = (d.root_link_pos_w.torch - origin)[R][a]
            rec["root_quat"][t, a] = d.root_link_quat_w.torch[R][a]
            rec["joint_pos"][t, a] = d.joint_pos.torch[R][:, order][a]
            rec["item_pos"][t, a] = (item.data.root_link_pos_w.torch - origin)[R][a]
            rec["item_quat"][t, a] = item.data.root_link_quat_w.torch[R][a]

    def tell(cmd: torch.Tensor) -> None:
        command.vel_command_b[:] = cmd
        command.is_standing_env[:] = False

    with torch.inference_mode():
        obs = env.get_observations()
        if HANDED:  # what the walk first sees must be the state just written, not the reset's
            u.scene.update(dt=u.physics_dt)
            u.obs_buf = u.observation_manager.compute()
            obs = env.get_observations()
            handed["first_reading_is_the_written_state"] = bool((d.joint_pos.torch[ids] - joints_then[ids]).abs().max() < 1e-3)
            start_xy[ids] = root[:, :2]
        arm_term.arm_target[:] = open_pose
        everyone_ids = torch.arange(N, device=device)

        def put_item() -> None:
            pose = torch.cat([grab.grip_pos_w(u, forearm), d.body_link_quat_w.torch[:, forearm.body_ids].reshape(-1, 4)], dim=1)
            item.write_root_pose_to_sim_index(root_pose=pose, env_ids=everyone_ids)
            item.write_root_velocity_to_sim_index(root_velocity=z(N, 6), env_ids=everyone_ids)

        if args.item == "away":  # the control: the cube lies 30 m to the side, in no robot's way
            pose = torch.zeros(N, 7, device=device)
            pose[:, :3] = origin + torch.tensor([0.0, 30.0, grab.ITEM_SIZE / 2], device=device)
            pose[:, 3 + (3 if quat_order == "xyzw" else 0)] = 1.0
            item.write_root_pose_to_sim_index(root_pose=pose, env_ids=torch.arange(N, device=device))
            item.write_root_velocity_to_sim_index(root_velocity=z(N, 6), env_ids=torch.arange(N, device=device))
        tell(torch.zeros_like(table))
        record(0)
        for t in range(1, STEPS + 1):
            carrying = SETTLE < t <= SETTLE + CARRY
            tell(table if carrying else torch.zeros_like(table))
            if not HANDED:
                arm_term.arm_target[:] = carry_pose if SHUT <= t <= SETTLE + CARRY + STOP else open_pose
            elif t <= SETTLE + CARRY + STOP:  # the arm goes from where the grab left it to the carry pose; the claw keeps its squeeze
                a = min(1.0, t / ARM_MOVE)
                arm_term.arm_target[:, :2] = (1 - a) * start_arm + a * carry_pose[:2]
                arm_term.arm_target[:, 2] = claw_target
            else:
                arm_term.arm_target[:] = open_pose
            obs, _, _, _ = env.step(policy(obs))
            if args.item == "held" and PUT <= t < LET_GO:
                put_item()
            done = u.termination_manager.dones.clone()
            new_fall = alive & done
            fell |= new_fall
            fell_at[new_fall] = t * 0.02
            alive &= ~done  # the state after a reset is not this try's
            lived += alive
            gap = (grab.item_pos_w(u) - grab.grip_pos_w(u, forearm)).norm(dim=1)
            height = grab.item_pos_w(u)[:, 2] - origin[:, 2]
            held = alive & (gap < 0.04) & (height > low)
            if LET_GO <= t <= SETTLE + CARRY:
                new_loss = kept & ~held
                lost_at[new_loss & alive] = t * 0.02
                lost_low |= new_loss & alive & (gap < 0.04)
                carry_low = torch.where(kept & held, torch.minimum(carry_low, height), carry_low)
                if t == SETTLE + CARRY:
                    carry_gap, carry_height = gap.clone(), height.clone()
                kept &= held
                carry_steps += alive
                held_steps += held
                base_sum += (d.root_link_pos_w.torch[:, 2] - origin[:, 2]) * alive
                effort = torch.nan_to_num(robot.actuators.applied_effort.torch, nan=0.0).abs()
                claw_sum += effort[:, claw] * alive
                leg_over += (effort[:, legs] > RATED).float().mean(dim=1) * alive
                leg_peak = torch.maximum(leg_peak, effort[:, legs].amax(dim=1) * alive)
            if LET_GO <= t <= SETTLE + CARRY + STOP:
                kept_stop &= held
            if t == 1:
                gap_at_start = gap.clone()
            if t <= SETTLE:
                kept_hand_over &= held
            if t == SETTLE:
                base_at_go = (d.root_link_pos_w.torch[:, 2] - origin[:, 2]).clone()
                legs_at_go = (d.joint_pos.torch[:, legs] - stance).abs().mean(dim=1)
            if SETTLE < t <= SETTLE + CARRY:
                lying_steps += alive & (d.root_link_pos_w.torch[:, 2] - origin[:, 2] < 0.05)
                walk_steps += alive
            if SETTLE + 100 < t <= SETTLE + CARRY:  # the walk has had 2 s to get going
                v = torch.nan_to_num(d.root_lin_vel_b.torch, nan=0.0)
                w = torch.nan_to_num(d.root_ang_vel_b.torch, nan=0.0)
                did += torch.stack([v[:, 0], v[:, 1], w[:, 2]], dim=1) * alive[:, None]
                did_steps += alive
            record(t)
        end_gap = (grab.item_pos_w(u) - grab.grip_pos_w(u, forearm)).norm(dim=1)
        end_height = grab.item_pos_w(u)[:, 2] - origin[:, 2]
        put_down = alive & kept_stop & (end_height < low) & (grab.item_vel(u).norm(dim=1) < 0.05)
        still_in_claw = alive & kept_stop & (end_height >= low) & (end_gap < 0.04)
        moved = (d.root_link_pos_w.torch[:, :2] - start_xy).norm(dim=1)

    share = lambda mask: round(float(mask.float().mean()), 4) if mask.numel() else None  # noqa: E731
    mean_of = lambda v, mask: round(float(v[mask].mean()), 3) if mask.any() else None  # noqa: E731
    did_mean = did / did_steps.clamp(min=1)[:, None]

    def result(mask: torch.Tensor, cmd=None) -> dict:
        ok = mask & (did_steps > 0)
        r = {"robots": int(mask.sum()), "kept": share(kept[mask]), "kept_to_stop": share(kept_stop[mask]), "put_down": share(put_down[mask]),
             "still_in_claw_after_opening": share(still_in_claw[mask]), "fell": share(fell[mask]),
             "after_opening": {"cube_over_floor_mm": mean_of(end_height * 1000, mask & alive & kept_stop), "cube_from_grip_point_mm": mean_of(end_gap * 1000, mask & alive & kept_stop)},
             "seconds_to_loss_mean": mean_of(lost_at, mask & (lost_at > 0)),
             "lost_with_the_cube_still_in_the_claw_but_under_20_mm": share(lost_low[mask]),
             "cube_lowest_over_floor_while_kept_mm": mean_of(carry_low * 1000, mask & (carry_low < 1.0)),
             "at_end_of_carry": {"cube_within_40_mm_of_grip_point": share((alive & (carry_gap < 0.04))[mask]), "cube_from_grip_point_mm": mean_of(carry_gap * 1000, mask & alive),
                                 "cube_over_floor_mm": mean_of(carry_height * 1000, mask & alive)},
             "did": {"forward_m_s": mean_of(did_mean[:, 0], ok), "sideways_m_s": mean_of(did_mean[:, 1], ok), "turning_rad_s": mean_of(did_mean[:, 2], ok)},
             "body_over_floor_mm": mean_of(base_sum / carry_steps.clamp(min=1) * 1000, mask), "moved_from_start_m": mean_of(moved, mask & alive)}
        if cmd is not None:
            r["told"] = {"forward_m_s": cmd[1], "sideways_m_s": cmd[2], "turning_rad_s": cmd[3]}
            axis = max(range(3), key=lambda k: abs(cmd[1 + k]))
            if abs(cmd[1 + axis]) > 0 and ok.any():
                r["speed_share_of_told"] = round(float(did_mean[ok, axis].mean()) / cmd[1 + axis], 3)
        return r

    everyone = counted.clone()
    out.update(
        **result(everyone),
        by_command=[{"command": c[0], **result(counted & (which == k), c)} for k, c in enumerate(COMMANDS)],
        claw_torque_n_m=mean_of(claw_sum / carry_steps.clamp(min=1), everyone),
        legs_share_of_steps_over_rated_torque=round(float((leg_over / carry_steps.clamp(min=1))[counted].mean()), 4),
        robots_with_a_leg_at_the_limit=share((leg_peak >= 0.999 * MOTOR["effort"])[counted]),
        share_of_carry_time_with_the_body_under_50_mm=round(float((lying_steps.sum() / walk_steps.sum().clamp(min=1))), 4),
        parts_seconds={"settle": SETTLE * 0.02, "carry": CARRY * 0.02, "stop": STOP * 0.02, "drop": DROP * 0.02},
    )
    if HANDED:
        out["hand_over"] = {**handed, "kept_through_the_hand_over": share(kept_hand_over[counted]), "fell_in_the_hand_over": share((fell & (fell_at <= SETTLE * 0.02))[counted]),
                            "body_over_floor_mm_when_the_command_starts": mean_of(base_at_go * 1000, counted & (fell_at < 0) | counted & (fell_at > SETTLE * 0.02)),
                            "leg_joints_from_stance_rad_then": mean_of(legs_at_go, counted & ~(fell & (fell_at <= SETTLE * 0.02))),
                            "body_55_mm_up_or_more_when_the_command_starts": share((base_at_go >= 0.055)[counted])}
        items = grab.item_table(env_cfg.scene.item.spawn)
        mine = grab.item_index(N, device, len(items))
        edges = [0.0, 0.006, 0.009, 0.012, 0.016, 0.040]  # does an item held nearer the grip point last longer?
        out["by_item_from_grip_point_at_the_hand_over"] = [
            {"mm": [edges[k] * 1000, edges[k + 1] * 1000], "robots": int(m.sum()), "kept_through_the_hand_over": share(kept_hand_over[m]), "kept": share(kept[m]),
             "seconds_to_loss_mean": mean_of(lost_at, m & (lost_at > 0))}
            for k in range(len(edges) - 1) for m in [counted & (gap_at_start >= edges[k]) & (gap_at_start < edges[k + 1])]]
        out["by_item"] = [{"shape": items[k]["shape"], "size_mm": [round(v * 1000, 1) for v in items[k]["size_m"]], "mass_g": round(items[k]["mass_kg"] * 1000, 1),
                           "robots": int((counted & (mine == k)).sum()), "kept": share(kept[counted & (mine == k)]), "put_down": share(put_down[counted & (mine == k)]), "fell": share(fell[counted & (mine == k)])} for k in range(len(items))]

    if K:
        os.makedirs(args.record_dir, exist_ok=True)
        pos = rec["root_pos"].cpu().numpy()
        length = np.isfinite(pos[:, :, 0]).sum(axis=0) - 1
        np.savez_compressed(os.path.join(args.record_dir, "poses.npz"), length=length, **{k: v.cpu().numpy() for k, v in rec.items()})
        meta = {"rate_hz": 50, "steps": STEPS, "joints": JOINTS, "quat_order": quat_order, "task": TASK, "run": out["run"], "iteration": iteration,
                "channels": {"root_pos": "metres; x and y from where the robot started, z above the floor", "item_pos": "the cube's middle, as root_pos", "item_quat": quat_order,
                             "length": "the last step with a pose: the step before a fall, or `steps`"},
                "parts_steps": {"settle": SETTLE, "carry": CARRY, "stop": STOP, "drop": DROP},
                "item": {"shape": "box", "size_m": [SIZE] * 3, "mass_kg": grab.ITEM_MASS, "colour_rgb": [1.0, 0.45, 0.40]}}
        episodes = [{"episode": k, "robot": r, "command": COMMANDS[int(which[r])][0], "counted": bool(counted[r]), "kept": bool(kept[r]), "kept_to_stop": bool(kept_stop[r]), "put_down": bool(put_down[r]),
                     "fell": bool(fell[r]), "seconds_to_loss": round(float(lost_at[r]), 2) if lost_at[r] > 0 else None, "seconds": round(float(length[k]) * 0.02, 2)} for k, r in enumerate(R.tolist())]
        if HANDED:  # each try has its own item; render.py draws it in place of meta's
            for k, r in enumerate(R.tolist()):
                episodes[k]["item"] = items[int(mine[r])]
        json.dump({"meta": meta, "episodes": episodes}, open(os.path.join(args.record_dir, "episodes.json"), "w"), separators=(",", ":"))
        out["recorded"] = {"folder": os.path.basename(os.path.abspath(args.record_dir)), "robots": K}
    json.dump(out, open(args.out, "w"), indent=1)
    print("RESULT", json.dumps(out))
