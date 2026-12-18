#!/usr/bin/env python3
"""The grab's test (research 0044): does a trained grab pick the item up and keep hold of it?

    cd /workspace/isaaclab && uv run python /workspace/Scorbi/training/tools/check_grab.py \
        --run logs/rsl_rl/scorbi_flat/<run> --iteration last --out x.json --record_dir walks/

Every robot stands at its origin with the item where the task's own reset puts it, and gets one try
of --seconds. The nominal robot: no noise on what it measures, and the policy's mean action (no
exploration noise). A try ends early when the robot falls or knocks the item out of reach.

  picked up   the item was 30 mm off the floor within 40 mm of the point between the fingers (the task's `held`)
  held 2 s    the longest unbroken hold was 2 s or more: the plan's pass line for a grab
  dropped     it was held for 0.5 s or more and was back on the floor before the try ended
  held still  as held, with the item within 20 mm of that point and moving slower than 0.1 m/s: the first probe
              "held" a cube it was juggling (research 0044). `held_still_2s` is the pass line from here on.
  held standing  as held, with the body's origin at 85% of its standing height or more (62 mm): from `grab_prod_a` on
              the robot sinks onto its belly while it holds, and a walk cannot start from there (research 0066).
  held slow   as held, with the item moving slower than 0.1 m/s, and no line on where in the claw it sits: the 20 mm
              was set for a 25 mm cube, and a flat or a tall box held quietly fails it by its size (research 0061).

It also says whether a servo could do what the policy did: the share of control steps a joint turned faster
than the servo's 9.6 rad/s, how far joints were pushed past their ranges, and how far the body wandered.

  --driver zero   the control: every action zero (the robot stands with its claw open)
  --driver hand   no policy: is a pinch a hold in this simulator? The robot stands, points its claw straight down 50 mm
                  over the floor, and the item is put between the open fingers and kept there for half a second while
                  the claw closes. Then it is let go. Each robot closes its claw to a different angle, from just
                  touching to fully shut. Adds `hand`: how long the item stayed, by how hard the claw pushed.

Writes one JSON object and prints it after the word RESULT. --record_dir also keeps the poses of the
first --record robots and of their items, for render.py.
"""
import argparse
import contextlib
import json
import math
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
from scorbi_lab.robot import JOINTS, LEG_JOINTS, MOTOR, STAND_HEIGHT  # noqa: E402

RATED = 0.36  # N m: the servo's rated torque (training plan); its limit in the simulator is MOTOR["effort"]

parser = argparse.ArgumentParser()
parser.add_argument("--task", default="Scorbi-Grab")
parser.add_argument("--driver", default="policy", choices=["policy", "zero", "hand"])
parser.add_argument("--run", default=None)
parser.add_argument("--iteration", default="last")
parser.add_argument("--seconds", type=float, default=10.0, help="training episodes are 8 s; longer shows whether it keeps hold")
parser.add_argument("--num_envs", type=int, default=1024)
parser.add_argument("--out", required=True)
parser.add_argument("--record_dir", default=None)
parser.add_argument("--contacts", default="", help="for --driver hand: try other contact settings, as cone=elliptic,impratio=100,dt=0.0025,friction=1.5")
parser.add_argument("--in_hand", type=float, default=0.0, help="for a task whose tries can start with the item in the claw (Scorbi-Grab-Hand): the share that do. 0: all start on the floor")
parser.add_argument("--record", type=int, default=64, help="robots kept for render.py: the first ones")
parser.add_argument("--record_for_carry", action="store_true", help="record the robots check_carry.py --from_state records (every item with every one of its eight commands), so a try's grab and its carry can be shown as one")
parser.add_argument("--from_approach", default=None, help="start where a walk up to the item stopped (the .npz of check_approach.py, the same number of robots): the item where the point truly was, the remembered place what the robot believed, the body at the height and the joints in the pose the walk stopped in. For a blind task (research 0111)")
parser.add_argument("--own_pose", action="store_true", help="with --from_approach: the grab's own start pose in place of the walk's; the item and the remembered place stay the approach's")
parser.add_argument("--by_robot", default=None, help="write each robot's own servos and weight beside how its try went (.npz): which robots of a task with randomised robots drop (research 0114)")
parser.add_argument("--late", default=None, help="for a task with late joint readings (the -Real tasks): the share of robots that read late / by how many control steps, as 1.0/5 for every robot 0.1 s late. Without it, the task's own (half, one step)")
parser.add_argument("--save_state", default=None, help="write every robot's and item's state at the last step (.npz), for check_carry.py --from_state")
add_launcher_args(parser)
parser.set_defaults(device=None, visualizer=["newton_gl"])
args, hydra_args = setup_preset_cli(parser, sys.argv[1:])
sys.argv = [sys.argv[0]] + hydra_args
assert (args.driver == "policy") == bool(args.run), "--driver policy needs --run, and only it"
TASK = args.task
STEPS = int(round(args.seconds / 0.02))

env_cfg, agent_cfg = resolve_task_config(TASK, "rsl_rl_cfg_entry_point")
env_cfg.scene.num_envs = args.num_envs
env_cfg.seed = 0
env_cfg.observations.policy.enable_corruption = False
env_cfg.episode_length_s = 1000.0  # no time up inside a try

for pair in filter(None, args.contacts.split(",")):
    key, value = pair.split("=")
    if key == "cone":
        env_cfg.sim.physics.solver_cfg.cone = value
    elif key == "impratio":
        env_cfg.sim.physics.solver_cfg.impratio = float(value)
    elif key == "dt":  # the control step stays 0.02 s
        env_cfg.sim.dt = float(value)
        env_cfg.decimation = int(round(0.02 / float(value)))
        env_cfg.sim.render_interval = env_cfg.decimation
    elif key == "substeps":
        env_cfg.sim.physics.num_substeps = int(value)
    elif key == "friction":
        for spawn in getattr(env_cfg.scene.item.spawn, "assets_cfg", [env_cfg.scene.item.spawn]):  # one item, or one of several for each robot
            spawn.physics_material.static_friction = spawn.physics_material.dynamic_friction = float(value)
        if hasattr(env_cfg.events, "item_friction"):  # a task that draws the item's friction: every robot gets this one
            env_cfg.events.item_friction.params["static_friction_range"] = env_cfg.events.item_friction.params["dynamic_friction_range"] = (float(value), float(value))
    elif key == "sight":  # for a task with wrong sight (Scorbi-Grab-Seen and after): how far off on each axis [m]; 0 is right sight but for the jitter
        off = [float(v) for v in value.split("/")]  # one number, or ahead/side/up as 0.03/0.015/0.01
        env_cfg.events.sight.params["off_by"] = off[0] if len(off) == 1 else tuple(off)
    else:
        raise SystemExit(f"--contacts: unknown setting {key}")

if hasattr(env_cfg.events, "in_hand"):
    env_cfg.events.in_hand.params["share"] = args.in_hand
if args.late:
    from scorbi_lab.real import set_late

    set_late(env_cfg, args.late)

out = {k: getattr(args, k) for k in ("task", "driver", "seconds", "num_envs", "contacts", "in_hand", "late")}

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

    policy = None
    if args.run:
        run = os.path.abspath(args.run)
        saved = [c["iteration"] for c in json.load(open(os.path.join(run, "scorbi", "checkpoints.json")))]
        iteration = saved[-1] if args.iteration == "last" else int(args.iteration)
        agent_cfg = handle_deprecated_rsl_rl_cfg(agent_cfg, check_rsl_rl_version())
        runner = create_rsl_rl_runner(env, agent_cfg)
        runner.load(os.path.join(run, "scorbi", f"ckpt_{iteration}.pt"), load_cfg={"actor": True})
        policy = runner.get_inference_policy(device=device)
        out["run"], out["iteration"] = os.path.basename(run), iteration

    forearm = SceneEntityCfg("robot", body_names="forearm")
    forearm.resolve(u.scene)
    names = list(robot.joint_names)
    order = [names.index(j) for j in JOINTS]
    claw, legs = names.index("claw"), [names.index(j) for j in LEG_JOINTS]
    arm = [names.index("arm_shoulder"), names.index("arm_elbow")]
    identity = d.default_root_pose.torch[0, 3:7].tolist()
    quat_order = "xyzw" if abs(identity[3]) > 0.5 else "wxyz"

    K = min(args.record, N) if args.record_dir else 0
    z = lambda *shape: torch.zeros(*shape, device=device)  # noqa: E731
    nan = lambda *shape: torch.full(shape, float("nan"), device=device)  # noqa: E731
    R = torch.arange(K, device=device) * (N // max(K, 1)) if grab.item_half(u) is not None else torch.arange(K, device=device)  # the recorded robots: spread over the items where robots have different ones
    if args.record_for_carry:
        R = torch.arange(K, device=device) * (N // max(K, 1)) + torch.arange(K, device=device) % 8
    rec = {"root_pos": nan(STEPS + 1, K, 3), "root_quat": nan(STEPS + 1, K, 4), "joint_pos": nan(STEPS + 1, K, len(JOINTS)), "item_pos": nan(STEPS + 1, K, 3), "item_quat": nan(STEPS + 1, K, 4)}

    alive = torch.ones(N, dtype=torch.bool, device=device)
    fell, away = torch.zeros_like(alive), torch.zeros_like(alive)
    lived = z(N)  # control steps before the try ended
    held_steps, run_now, run_best = z(N), z(N), z(N)
    first_held = torch.full((N,), -1.0, device=device)
    dropped = torch.zeros_like(alive)
    top_rise, near_sum = z(N), z(N)
    claw_sum, arm_peak, leg_peak = z(N), z(N), z(N)
    at_first = {k: nan(N) for k in ("base_height_mm", "pitch_deg", "claw_rad", "grip_to_item_mm")}
    clear_sum = z(N)  # while held: how far the item's underside is over the floor [m]
    still_steps, still_now, still_best = z(N), z(N), z(N)
    slow_now, slow_best = z(N), z(N)
    level_now, level_best, level_steps, tilt_sum = z(N), z(N), z(N), z(N)  # while held: is the body up and within 10 degrees of level, and how far it is tilted
    tall_now, tall_best, tall_steps, base_sum, legs_sum = z(N), z(N), z(N), z(N), z(N)  # while held: is the body standing, how high is it, how far are the legs from the stance
    groups = {"legs": legs, "arm": arm, "claw": [claw]}
    over, fastest = {k: z(N) for k in groups}, {k: z(N) for k in groups}
    limits = d.joint_pos_limits.torch
    past_steps, past_most, path = z(N), z(N), z(N)
    last_xy = d.root_link_pos_w.torch[:, :2].clone()

    def record(t: int) -> None:
        if K:
            a = alive[R]
            rec["root_pos"][t, a] = (d.root_link_pos_w.torch - origin)[R][a]
            rec["root_quat"][t, a] = d.root_link_quat_w.torch[R][a]
            rec["joint_pos"][t, a] = d.joint_pos.torch[R][:, order][a]
            rec["item_pos"][t, a] = (item.data.root_link_pos_w.torch - origin)[R][a]
            rec["item_quat"][t, a] = item.data.root_link_quat_w.torch[R][a]

    # --driver hand: the arm's two joints and the claw, as actions (target = offset + scale x action; grab.TARGETS)
    HAND = args.driver == "hand"
    ARM_DOWN, PUT, SHUT, LET_GO = (0.0, -math.pi / 2), 25, 35, 50  # shoulder and elbow [rad]; control steps
    shut_to = torch.linspace(0.06, float(d.joint_pos_limits.torch[0, claw, 0]), N, device=device)  # a 25 mm cube just touches at about 0.06 rad
    kept, kept_steps = torch.ones(N, dtype=torch.bool, device=device), z(N)
    gap_end, squeeze_sum = nan(N), z(N)

    def hand_actions(t: int) -> torch.Tensor:
        a = z(N, env.num_actions)
        a[:, 12] = (ARM_DOWN[0] - grab.STAND["arm_shoulder"]) / 1.0
        a[:, 13] = (ARM_DOWN[1] - grab.STAND["arm_elbow"]) / 1.0
        if t >= SHUT:
            a[:, 14] = (shut_to - grab.CLAW_OPEN) / 0.7
        return a

    def put_item() -> None:
        pose = torch.cat([grab.grip_pos_w(u, forearm), d.body_link_quat_w.torch[:, forearm.body_ids].reshape(-1, 4)], dim=1)
        ids = torch.arange(N, device=device)
        item.write_root_pose_to_sim_index(root_pose=pose, env_ids=ids)
        item.write_root_velocity_to_sim_index(root_velocity=z(N, 6), env_ids=ids)

    holds, held_before = z(N), torch.zeros(N, dtype=torch.bool, device=device)
    before_steps, before_v, before_w, before_w_most, leg_over = z(N), z(N), z(N), z(N), z(N)
    with torch.inference_mode():
        if args.from_approach:
            s = np.load(args.from_approach)
            assert list(s["joint_names"]) == names and len(s["true_end"]) == N, "the approach's robots are not this test's"
            load = lambda k: torch.tensor(s[k], dtype=torch.float32, device=device)  # noqa: E731
            true_end, believed, stopped_at = load("true_end"), load("believed_end"), load("height_end")
            ids = torch.arange(N, device=device)
            if not args.own_pose:
                pose = d.default_root_pose.torch.clone()
                pose[:, :3] += origin
                pose[:, 2] = origin[:, 2] + stopped_at
                robot.write_root_pose_to_sim_index(root_pose=pose, env_ids=ids)
                robot.write_root_velocity_to_sim_index(root_velocity=z(N, 6), env_ids=ids)
                robot.write_joint_position_to_sim_index(position=load("joint_pos_end"), env_ids=ids)
                robot.write_joint_velocity_to_sim_index(velocity=z(N, len(names)), env_ids=ids)
            at = torch.cat([item.data.root_link_pos_w.torch, item.data.root_link_quat_w.torch], dim=1).clone()  # the height and the turn the reset gave it stay
            at[:, :2] = origin[:, :2] + true_end[:, :2]
            item.write_root_pose_to_sim_index(root_pose=at, env_ids=ids)
            item.write_root_velocity_to_sim_index(root_velocity=z(N, 6), env_ids=ids)
            # the remembered place is what the robot believed; in height, as far off as it is from the walk's pose, in either pose
            u.sight_error[:, :2] = believed[:, :2] - true_end[:, :2]
            u.sight_error[:, 2] = believed[:, 2] - (at[:, 2] - origin[:, 2] - stopped_at)
            out["from_approach"] = {"file": os.path.basename(args.from_approach), "pose": "the grab's own" if args.own_pose else "the walk's", "body_height_mm_mean": round(float(stopped_at.mean()) * 1000, 1),
                                    "remembered_off_mm_abs_p95": [round(float(torch.quantile(u.sight_error[:, k].abs(), 0.95)) * 1000, 1) for k in range(3)]}
        obs = env.get_observations()
        start_b = grab.item_pos_b(u).clone()  # where the item lay, from the body
        record(0)
        for t in range(1, STEPS + 1):
            actions = policy(obs) if policy is not None else hand_actions(t) if HAND else z(N, env.num_actions)
            obs, _, _, _ = env.step(actions)
            if HAND and PUT <= t < LET_GO:
                put_item()
            done_fell, done_any = u.termination_manager.terminated.clone(), u.termination_manager.dones.clone()
            fell |= alive & done_fell
            away |= alive & done_any & ~done_fell
            alive &= ~done_any  # the state after a reset is not this try's
            lived += alive
            rise = grab.item_rise(u)
            gap = grab.grip_to_item(u, forearm).norm(dim=1)
            held = alive & (rise >= grab.LIFT) & (gap < 0.04)
            held_steps += held
            run_now = (run_now + 1) * held
            run_best = torch.maximum(run_best, run_now)
            holds += held & ~held_before
            held_before = held.clone()
            before = alive & (first_held < 0)  # the pick-up: every step up to the first hold
            before_steps += before
            v_body = torch.nan_to_num(d.root_lin_vel_b.torch, nan=0.0).norm(dim=1)
            w_body = torch.nan_to_num(d.root_ang_vel_b.torch, nan=0.0).norm(dim=1)
            before_v += v_body * before
            before_w += w_body * before
            before_w_most = torch.maximum(before_w_most, w_body * before)
            new = held & (first_held < 0)
            if new.any():
                g = d.projected_gravity_b.torch
                at_first["base_height_mm"][new] = (d.root_link_pos_w.torch[:, 2] - origin[:, 2])[new] * 1000
                at_first["pitch_deg"][new] = torch.rad2deg(torch.atan2(g[:, 0], -g[:, 2]))[new]  # nose down is positive
                at_first["claw_rad"][new] = d.joint_pos.torch[:, claw][new]
                at_first["grip_to_item_mm"][new] = gap[new] * 1000
                first_held[new] = t * 0.02
            dropped |= alive & (run_best >= 25) & ~held & (rise < 0.005)
            top_rise = torch.maximum(top_rise, rise * alive)
            effort = torch.nan_to_num(robot.actuators.applied_effort.torch, nan=0.0).abs()
            leg_over += (effort[:, legs] > RATED).float().mean(dim=1) * alive
            claw_sum += effort[:, claw] * held
            near_sum += gap * held
            clear_sum += rise * held
            arm_peak = torch.maximum(arm_peak, effort[:, arm].amax(dim=1) * alive)
            leg_peak = torch.maximum(leg_peak, effort[:, legs].amax(dim=1) * alive)
            still = held & (gap < grab.STRICT_NEAR) & (grab.item_vel(u).norm(dim=1) < grab.STILL)
            still_steps += still
            still_now = (still_now + 1) * still
            still_best = torch.maximum(still_best, still_now)
            slow = held & (grab.item_vel(u).norm(dim=1) < grab.STILL)  # the same without the 20 mm, which a box of another size fails by where it sits (research 0061)
            slow_now = (slow_now + 1) * slow
            slow_best = torch.maximum(slow_best, slow_now)
            base_h = grab.base_height(u)
            tall = held & (base_h >= grab.TALL * grab.STAND_HEIGHT)  # held with the body standing: a walk can start from there (research 0066)
            tall_steps += tall
            tall_now = (tall_now + 1) * tall
            tall_best = torch.maximum(tall_best, tall_now)
            base_sum += base_h * held
            tilt = torch.rad2deg(torch.asin(grab.body_tilt_sin(u)))
            level = tall & (tilt < grab.LEVEL)  # held standing and level (research 0072)
            level_steps += level
            level_now = (level_now + 1) * level
            level_best = torch.maximum(level_best, level_now)
            tilt_sum += tilt * held
            legs_sum += grab.legs_from_stance(u).abs().mean(dim=1) * held
            speed = torch.nan_to_num(d.joint_vel.torch, nan=0.0).abs()
            for name, cols in groups.items():
                over[name] += (speed[:, cols] > MOTOR["velocity"]).float().mean(dim=1) * alive
                fastest[name] = torch.maximum(fastest[name], speed[:, cols].amax(dim=1) * alive)
            q = torch.nan_to_num(d.joint_pos.torch, nan=0.0)
            past = torch.maximum(limits[..., 0] - q, q - limits[..., 1]).clamp(min=0.0).amax(dim=1)
            past_steps += (past > 0.02) * alive
            past_most = torch.maximum(past_most, past * alive)
            if HAND and t > LET_GO:
                kept &= alive & (gap < grab.STRICT_NEAR)  # its middle within 20 mm of the point between the fingers
                kept_steps += kept
                squeeze_sum += effort[:, claw] * kept
                gap_end = torch.where(kept, gap, gap_end)
            xy = torch.nan_to_num(d.root_link_pos_w.torch[:, :2], nan=0.0)
            path += (xy - last_xy).norm(dim=1) * alive
            last_xy = xy.clone()
            record(t)

    n_held = held_steps.clamp(min=1)
    picked = first_held > 0
    passed = run_best >= 100  # 2 s
    share = lambda mask: round(float(mask.float().mean()), 4)  # noqa: E731
    mean_of = lambda v, mask: round(float(v[mask].mean()), 3) if mask.any() else None  # noqa: E731
    out.update(
        picked_up=share(picked),
        held_2s=share(passed),
        held_to_the_end=share(alive & (run_now > 0)),
        held_still_2s=share(still_best >= 100),
        held_slow_2s=share(slow_best >= 100),
        held_standing_2s=share(tall_best >= 100),
        held_standing_level_2s=share(level_best >= 100),
        share_of_time_held_still=round(float((still_steps / STEPS).mean()), 4),
        # how the pick-up and the hold look: a lunge, a tremble, letting go and taking again
        pick_up={"body_speed_m_s_mean": mean_of(before_v / before_steps.clamp(min=1), picked), "body_turning_rad_s_mean": mean_of(before_w / before_steps.clamp(min=1), picked),
                 "body_turning_rad_s_fastest_mean": mean_of(before_w_most, picked)},
        holds_started_mean=mean_of(holds, picked),
        legs_share_of_steps_over_rated_torque=round(float((leg_over / lived.clamp(min=1)).mean()), 4),
        longest_still_hold_seconds_mean=round(float(still_best.mean()) * 0.02, 2),
        joint_speed={name: {"share_of_steps_over_servo_speed": round(float((over[name] / lived.clamp(min=1)).mean()), 4), "fastest_rad_s_mean": round(float(fastest[name].mean()), 1)} for name in groups},
        joints_past_range={"share_of_steps_over_0.02_rad": round(float((past_steps / lived.clamp(min=1)).mean()), 4), "furthest_rad": round(float(past_most.max()), 3)},
        body_path_m_mean=round(float(path.mean()), 3),
        servo_speed_rad_s=MOTOR["velocity"],
        dropped=share(dropped),
        fell=share(fell),
        item_knocked_away=share(away),
        never_off_the_floor=share(top_rise < 0.005),
        share_of_time_held=round(float((held_steps / STEPS).mean()), 4),
        seconds_to_first_hold={"mean": mean_of(first_held, picked), "p90": round(float(torch.quantile(first_held[picked], 0.9)), 2) if picked.any() else None},
        at_first_hold={k: mean_of(v, picked) for k, v in at_first.items()},
        while_held={
            "claw_torque_n_m": mean_of(claw_sum / n_held, picked),
            "claw_torque_share_of_rated": mean_of(claw_sum / n_held / RATED, picked),
            "grip_to_item_mm": mean_of(near_sum / n_held * 1000, picked),
            "item_underside_over_floor_mm": mean_of(clear_sum / n_held * 1000, picked),
            "body_over_floor_mm": mean_of(base_sum / n_held * 1000, picked),
            "share_of_held_time_standing": mean_of(tall_steps / n_held, picked),
            "body_tilt_deg": mean_of(tilt_sum / n_held, picked),
            "share_of_held_time_standing_level": mean_of(level_steps / n_held, picked),
            "leg_joints_from_stance_rad": mean_of(legs_sum / n_held, picked),
        },
        peak_torque_share_of_limit={"arm": round(float(arm_peak.mean()) / MOTOR["effort"], 3), "legs": round(float(leg_peak.mean()) / MOTOR["effort"], 3),
                                    "robots_with_a_leg_at_the_limit": share(leg_peak >= 0.999 * MOTOR["effort"]), "robots_with_the_arm_at_the_limit": share(arm_peak >= 0.999 * MOTOR["effort"])},
        stand_height_mm=round(STAND_HEIGHT * 1000, 1),
    )
    if HAND:
        free = (STEPS - LET_GO) * 0.02
        groups8 = torch.arange(N, device=device) * 8 // N
        out["hand"] = {
            "seconds_after_letting_go": round(free, 2),
            "kept_to_the_end": share(kept),
            "by_claw_target": [{"claw_told_to_rad": [round(float(shut_to[groups8 == k][0]), 3), round(float(shut_to[groups8 == k][-1]), 3)],
                                "kept_to_the_end": share(kept[groups8 == k]), "seconds_kept_mean": round(float(kept_steps[groups8 == k].mean()) * 0.02, 2),
                                "seconds_kept_longest": round(float(kept_steps[groups8 == k].max()) * 0.02, 2),
                                "claw_torque_n_m_while_kept": round(float((squeeze_sum / kept_steps.clamp(min=1))[groups8 == k].mean()), 3),
                                "item_from_grip_mm_at_the_end": round(float(gap_end[groups8 == k].nanmean()) * 1000, 1) if kept[groups8 == k].any() else None} for k in range(8)],
        }
    # by where the item lay: ahead of the body's origin, and to the side
    ahead, side = start_b[:, 0], start_b[:, 1].abs()
    edges = torch.linspace(float(ahead.min()), float(ahead.max()) + 1e-6, 4, device=device)
    out["held_2s_by_distance_ahead"] = [{"from_m": round(float(edges[k]), 3), "to_m": round(float(edges[k + 1]), 3), "held_2s": share(passed[(ahead >= edges[k]) & (ahead < edges[k + 1])])} for k in range(3)]
    out["held_2s_by_side"] = {"within_15mm": share(passed[side < 0.015]), "15_to_40mm": share(passed[side >= 0.015])}

    # by item, where the robots have different ones (Scorbi-Grab-Items): robot k has item k modulo their number, checked against the model
    half = grab.item_half(u)
    which = None
    if half is not None:
        items = grab.item_table(u.cfg.scene.item.spawn)
        which = grab.item_index(N, device, len(items))
        sizes = torch.tensor([i["size_m"] for i in items], device=device)
        masses = torch.tensor([i["mass_kg"] for i in items], device=device)
        mass = torch.nan_to_num(item.data.body_mass.torch, nan=0.0).reshape(N, -1)[:, 0]
        if all(i["shape"] == "box" for i in items):  # a box's size is read from the model; a ball's or a cylinder's is the table's, by block
            assert torch.allclose(2 * half, sizes[which], atol=1e-4), f"the model's item sizes are not the table's in blocks: every {N // 16}th robot has {(2 * half[:: N // 16]).tolist()}"
        assert torch.allclose(mass, masses[which], atol=1e-4), f"the model's item masses are not the table's in blocks: every {N // 16}th robot has {mass[:: N // 16].tolist()}"
        out["by_item"] = [{"shape": items[k]["shape"], "size_mm": [round(v * 1000, 1) for v in items[k]["size_m"]], "mass_g": round(items[k]["mass_kg"] * 1000, 1), "robots": int((which == k).sum()),
                           "picked_up": share(picked[which == k]), "held_2s": share(passed[which == k]), "held_still_2s": share((still_best >= 100)[which == k]), "held_slow_2s": share((slow_best >= 100)[which == k]), "held_standing_2s": share((tall_best >= 100)[which == k]),
                           "dropped": share(dropped[which == k]), "fell": share(fell[which == k]), "knocked_away": share(away[which == k]), "share_of_time_held": round(float((held_steps / STEPS)[which == k].mean()), 4),
                           "claw_torque_n_m_while_held": mean_of((claw_sum / n_held)[which == k], picked[which == k])} for k in range(len(items))]

    if args.by_robot:
        cpu = lambda t: t.detach().cpu().numpy()  # noqa: E731
        late = u.__dict__.get("_scorbi_sensing", {}).get("late")
        np.savez_compressed(args.by_robot, picked_up=cpu(picked), dropped=cpu(dropped), held_to_the_end=cpu(alive & (run_now > 0)), fell=cpu(fell), knocked_away=cpu(away), holds_started=cpu(holds),
                            joint_names=np.array(names), torque_limit=cpu(d.joint_effort_limits.torch), stiffness=cpu(d.joint_stiffness.torch), damping=cpu(d.joint_damping.torch),
                            base_mass=cpu(d.body_mass.torch[:, list(robot.body_names).index("base")]), claw_torque_while_held=cpu(claw_sum / n_held), item_ahead=cpu(start_b[:, 0]), item_side=cpu(start_b[:, 1]),
                            joints_read_late=cpu(late) if late is not None else np.zeros(N, dtype=bool),
                            joints_read_late_steps=cpu(u.__dict__["_scorbi_sensing"]["late_steps"]) if late is not None else np.zeros(N, dtype=int))
    if args.save_state:  # the hand-over to check_carry.py: where everything is and how fast it moves, at the last step
        state = {"alive": alive, "held": held, "joint_pos": d.joint_pos.torch, "joint_vel": d.joint_vel.torch,
                 "root_pose": torch.cat([d.root_link_pos_w.torch - origin, d.root_link_quat_w.torch], dim=1), "root_vel": d.root_com_vel_w.torch,
                 "item_pose": torch.cat([item.data.root_link_pos_w.torch - origin, item.data.root_link_quat_w.torch], dim=1), "item_vel": item.data.root_com_vel_w.torch}
        half = grab.item_half(u)
        if half is not None:
            state["item_half"] = half
        np.savez_compressed(args.save_state, joint_names=np.array(names), quat_order=quat_order, task=TASK, run=str(out.get("run")), iteration=int(out.get("iteration") or -1), seconds=args.seconds,
                            **{k: v.detach().cpu().numpy() for k, v in state.items()})
        out["saved_state"] = {"file": os.path.basename(args.save_state), "robots_holding": int((alive & held).sum())}
    if K:
        os.makedirs(args.record_dir, exist_ok=True)
        pos = rec["root_pos"].cpu().numpy()
        length = np.isfinite(pos[:, :, 0]).sum(axis=0) - 1
        np.savez_compressed(os.path.join(args.record_dir, "poses.npz"), length=length, **{k: v.cpu().numpy() for k, v in rec.items()})
        meta = {"rate_hz": 50, "steps": STEPS, "joints": JOINTS, "quat_order": quat_order, "task": TASK, "run": out.get("run"), "iteration": out.get("iteration"),
                "channels": {"root_pos": "metres; x and y from where the robot started, z above the floor", "item_pos": "the item's middle, as root_pos", "item_quat": quat_order,
                             "length": "the last step with a pose: the step before a fall or before the item was knocked away, or `steps`"},
                "item": {"shape": "box", "size_m": [grab.ITEM_SIZE] * 3, "mass_kg": grab.ITEM_MASS, "colour_rgb": [1.0, 0.45, 0.40]}}
        episodes = [{"episode": k, "picked_up": bool(picked[r]), "held_2s": bool(passed[r]), "held_still_2s": bool(still_best[r] >= 100), "longest_still_hold_seconds": round(float(still_best[r]) * 0.02, 2), "seconds_to_first_hold": round(float(first_held[r]), 2) if picked[r] else None,
                     "longest_hold_seconds": round(float(run_best[r]) * 0.02, 2), "dropped": bool(dropped[r]), "fell": bool(fell[r]), "item_knocked_away": bool(away[r]),
                     "item_ahead_m": round(float(ahead[r]), 3), "item_side_m": round(float(start_b[r, 1]), 3), "seconds": round(float(length[k]) * 0.02, 2)} for k, r in enumerate(R.tolist())]
        if which is not None:  # each recorded try has its own item; render.py draws it in place of meta's
            for k, r in enumerate(R.tolist()):
                episodes[k]["item"] = items[int(which[r])]
                episodes[k]["robot"] = r
        json.dump({"meta": meta, "episodes": episodes}, open(os.path.join(args.record_dir, "episodes.json"), "w"), separators=(",", ":"))
        out["recorded"] = {"folder": os.path.basename(os.path.abspath(args.record_dir)), "robots": K}
    json.dump(out, open(args.out, "w"), indent=1)
    print("RESULT", json.dumps(out))
