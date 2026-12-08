#!/usr/bin/env python3
"""The get-up's test (research 0058): dropped turned any way, is the robot standing afterwards?

    cd /workspace/isaaclab && uv run python /workspace/Scorbi/training/tools/check_getup.py \
        --run logs/rsl_rl/scorbi_flat/<run> --iteration last --out x.json --record_dir tries/

Every robot is dropped as the task's own reset drops it and gets one try of --seconds. The nominal robot: no
noise on what it measures, and the policy's mean action.

  standing     the body's up within 15 degrees of the world's and its origin at 85% of the standing height or more
               (the task's `standing`)
  stood up     standing for an unbroken second at some time in the try
  stands at the end   standing on each of the try's last 50 control steps (1 s), with no joint faster than 1 rad/s

Each result is also given by how the robot lay 0.6 s after the drop, before a policy can have done much:
on its feet (up within 60 degrees), on its side (60 to 120), on its back (over 120).

  --driver zero   the control: every action zero (the stance is asked for from the first step)

It also says whether a servo could do it: the share of control steps a joint turned faster than the servo's
9.6 rad/s, the share on which a motor was over its rated torque, and how far joints were pushed past their ranges.

Writes one JSON object and prints it after the word RESULT. --record_dir keeps the poses of --record robots,
spread over all of them, for render.py.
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
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper  # noqa: E402
from isaaclab_tasks.utils import resolve_task_config, setup_preset_cli  # noqa: E402

import scorbi_lab  # noqa: E402,F401
from scorbi_lab import getup  # noqa: E402
from scorbi_lab.robot import JOINTS, LEG_JOINTS, MOTOR  # noqa: E402

RATED = 0.36  # N m: the servo's rated torque (training plan); its limit in the simulator is MOTOR["effort"]

parser = argparse.ArgumentParser()
parser.add_argument("--task", default="Scorbi-GetUp")
parser.add_argument("--driver", default="policy", choices=["policy", "zero"])
parser.add_argument("--run", default=None)
parser.add_argument("--iteration", default="last")
parser.add_argument("--seconds", type=float, default=8.0, help="training episodes are 6 s")
parser.add_argument("--num_envs", type=int, default=1024)
parser.add_argument("--out", required=True)
parser.add_argument("--record_dir", default=None)
parser.add_argument("--record", type=int, default=64, help="robots kept for render.py, spread over all of them")
add_launcher_args(parser)
parser.set_defaults(device=None, visualizer=["newton_gl"])
args, hydra_args = setup_preset_cli(parser, sys.argv[1:])
sys.argv = [sys.argv[0]] + hydra_args
assert (args.driver == "policy") == bool(args.run), "--driver policy needs --run, and only it"
TASK = args.task
LAY_AT = 30  # control steps after the drop at which how the robot lies is read: 0.6 s; in a task that lets it lie first, the step the policy gets the motors

env_cfg, agent_cfg = resolve_task_config(TASK, "rsl_rl_cfg_entry_point")
env_cfg.scene.num_envs = args.num_envs
env_cfg.seed = 0
env_cfg.observations.policy.enable_corruption = False
env_cfg.episode_length_s = 1000.0  # no time up inside a try
HOLD = int(round(getattr(env_cfg.actions.joint_pos, "hold_s", 0.0) / 0.02))  # control steps the task holds the pose the robot was let go in (Scorbi-GetUp-Lie)
if HOLD:
    LAY_AT = HOLD
STEPS = int(round(args.seconds / 0.02)) + HOLD  # --seconds is the time the policy has

out = {k: getattr(args, k) for k in ("task", "driver", "seconds", "num_envs")}

with launch_simulation(env_cfg, args), contextlib.ExitStack() as cleanup:
    import gymnasium as gym
    from isaaclab_rl.entrypoints.backends.train_rsl_rl import check_rsl_rl_version, create_rsl_rl_runner, handle_deprecated_rsl_rl_cfg

    env = gym.make(TASK, cfg=env_cfg)
    cleanup.callback(env.close)
    env = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    u = env.unwrapped
    device = u.device
    robot = u.scene["robot"]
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

    names = list(robot.joint_names)
    order = [names.index(j) for j in JOINTS]
    legs = [names.index(j) for j in LEG_JOINTS]
    arm = [names.index(j) for j in JOINTS if j not in LEG_JOINTS]
    identity = d.default_root_pose.torch[0, 3:7].tolist()
    quat_order = "xyzw" if abs(identity[3]) > 0.5 else "wxyz"

    K = min(args.record, N) if args.record_dir else 0
    z = lambda *shape: torch.zeros(*shape, device=device)  # noqa: E731
    nan = lambda *shape: torch.full(shape, float("nan"), device=device)  # noqa: E731
    R = torch.arange(K, device=device) * (N // max(K, 1))
    rec = {"root_pos": nan(STEPS + 1, K, 3), "root_quat": nan(STEPS + 1, K, 4), "joint_pos": nan(STEPS + 1, K, len(JOINTS))}

    alive = torch.ones(N, dtype=torch.bool, device=device)
    lost = torch.zeros_like(alive)  # the simulator lost the robot (the task's blow_up)
    lived = z(N)
    stand_now, stand_best, stand_steps = z(N), z(N), z(N)
    first_stood = torch.full((N,), -1.0, device=device)
    end_ok = torch.ones(N, dtype=torch.bool, device=device)
    lay_up = nan(N)  # the body's up along the world's (1 on its feet, -1 on its back) 0.6 s after the drop
    lay_still = torch.zeros(N, dtype=torch.bool, device=device)  # at that moment the body moves under 0.05 m/s and turns under 0.5 rad/s
    lay_low = nan(N)  # and its origin's height then [m]
    groups = {"legs": legs, "arm": arm}
    over_speed, fastest = {k: z(N) for k in groups}, {k: z(N) for k in groups}
    over_rated, at_limit, peak = {k: z(N) for k in groups}, {k: z(N) for k in groups}, {k: z(N) for k in groups}
    limits = d.joint_pos_limits.torch
    past_steps, past_most, path = z(N), z(N), z(N)
    last_xy = d.root_link_pos_w.torch[:, :2].clone()
    highest = z(N)

    def record(t: int) -> None:
        if K:
            a = alive[R]
            rec["root_pos"][t, a] = (d.root_link_pos_w.torch - origin)[R][a]
            rec["root_quat"][t, a] = d.root_link_quat_w.torch[R][a]
            rec["joint_pos"][t, a] = d.joint_pos.torch[R][:, order][a]

    with torch.inference_mode():
        obs = env.get_observations()
        record(0)
        for t in range(1, STEPS + 1):
            actions = policy(obs) if policy is not None else z(N, env.num_actions)
            obs, _, _, _ = env.step(actions)
            done = u.termination_manager.dones.clone()
            lost |= alive & done
            alive &= ~done  # the state after a reset is not this try's
            lived += alive
            up = -torch.nan_to_num(d.projected_gravity_b.torch, nan=0.0)[:, 2]
            if t == LAY_AT:
                lay_up = up.clone()
                lay_still = (torch.nan_to_num(d.root_lin_vel_b.torch, nan=9.0).norm(dim=1) < 0.05) & (torch.nan_to_num(d.root_ang_vel_b.torch, nan=9.0).norm(dim=1) < 0.5)
                lay_low = getup.base_height(u).clone()
            stands = alive & getup.standing(u) & (t > HOLD)  # standing in the pose it was let go in is not the policy's
            stand_steps += stands
            stand_now = (stand_now + 1) * stands
            stand_best = torch.maximum(stand_best, stand_now)
            new = (stand_now >= 50) & (first_stood < 0)
            first_stood[new] = (t - 49 - HOLD) * 0.02  # from the step the policy has the motors
            speed = torch.nan_to_num(d.joint_vel.torch, nan=0.0).abs()
            if t > STEPS - 50:
                end_ok &= stands & (speed.amax(dim=1) < 1.0)
            effort = torch.nan_to_num(robot.actuators.applied_effort.torch, nan=0.0).abs()
            for name, cols in groups.items():
                over_speed[name] += (speed[:, cols] > MOTOR["velocity"]).float().mean(dim=1) * alive
                fastest[name] = torch.maximum(fastest[name], speed[:, cols].amax(dim=1) * alive)
                over_rated[name] += (effort[:, cols] > RATED).float().mean(dim=1) * alive
                at_limit[name] += (effort[:, cols] >= 0.999 * MOTOR["effort"]).float().mean(dim=1) * alive
                peak[name] = torch.maximum(peak[name], effort[:, cols].amax(dim=1) * alive)
            q = torch.nan_to_num(d.joint_pos.torch, nan=0.0)
            past = torch.maximum(limits[..., 0] - q, q - limits[..., 1]).clamp(min=0.0).amax(dim=1)
            past_steps += (past > 0.02) * alive
            past_most = torch.maximum(past_most, past * alive)
            xy = torch.nan_to_num(d.root_link_pos_w.torch[:, :2], nan=0.0)
            path += (xy - last_xy).norm(dim=1) * alive
            last_xy = xy.clone()
            highest = torch.maximum(highest, getup.base_height(u) * alive)
            record(t)

    share = lambda mask: round(float(mask.float().mean()), 4) if mask.numel() else None  # noqa: E731
    mean_of = lambda v, mask: round(float(v[mask].mean()), 3) if mask.any() else None  # noqa: E731
    n = lived.clamp(min=1)
    stood = stand_best >= 50
    end_ok &= alive
    lay = {"on_its_feet": lay_up > 0.5, "on_its_side": (lay_up <= 0.5) & (lay_up >= -0.5), "on_its_back": lay_up < -0.5}

    def result(mask: torch.Tensor) -> dict:
        return {"robots": int(mask.sum()), "stood_up": share(stood[mask]), "stands_at_the_end": share(end_ok[mask]),
                "seconds_to_standing_mean": mean_of(first_stood, mask & stood), "share_of_time_standing": round(float((stand_steps / (STEPS - HOLD))[mask].mean()), 4) if mask.any() else None,
                "lay_still": share(lay_still[mask]), "body_height_mm_then": mean_of(lay_low * 1000, mask)}

    out.update(
        **result(torch.ones_like(alive)),
        seconds_to_standing_p90=round(float(torch.quantile(first_stood[stood], 0.9)), 2) if stood.any() else None,
        by_how_it_lay={k: result(v) for k, v in lay.items()},
        lost_by_the_simulator=share(lost),
        let_lie_seconds=HOLD * 0.02,
        joint_speed={k: {"share_of_steps_over_servo_speed": round(float((over_speed[k] / n).mean()), 4), "fastest_rad_s_mean": round(float(fastest[k].mean()), 1)} for k in groups},
        torque={k: {"share_of_steps_over_rated": round(float((over_rated[k] / n).mean()), 4), "share_of_steps_at_the_limit": round(float((at_limit[k] / n).mean()), 4),
                    "peak_share_of_limit_mean": round(float(peak[k].mean()) / MOTOR["effort"], 3)} for k in groups},
        joints_past_range={"share_of_steps_over_0.02_rad": round(float((past_steps / n).mean()), 4), "furthest_rad": round(float(past_most.max()), 3)},
        body_path_m_mean=round(float(path.mean()), 3),
        highest_body_mm_mean=round(float(highest.mean()) * 1000, 1),
        servo_speed_rad_s=MOTOR["velocity"],
        stand_height_mm=round(getup.STAND_HEIGHT * 1000, 1),
    )

    if K:
        os.makedirs(args.record_dir, exist_ok=True)
        pos = rec["root_pos"].cpu().numpy()
        length = np.isfinite(pos[:, :, 0]).sum(axis=0) - 1
        np.savez_compressed(os.path.join(args.record_dir, "poses.npz"), length=length, **{k: v.cpu().numpy() for k, v in rec.items()})
        meta = {"rate_hz": 50, "steps": STEPS, "joints": JOINTS, "quat_order": quat_order, "task": TASK, "run": out.get("run"), "iteration": out.get("iteration"),
                "channels": {"root_pos": "metres; x and y from the robot's origin, z above the floor", "length": "the last step with a pose"}}
        how = lambda r: next(k for k, v in lay.items() if bool(v[r]))  # noqa: E731
        episodes = [{"episode": k, "robot": r, "lay": how(r), "stood_up": bool(stood[r]), "stands_at_the_end": bool(end_ok[r]),
                     "seconds_to_standing": round(float(first_stood[r]), 2) if bool(stood[r]) else None, "seconds": round(float(length[k]) * 0.02, 2)} for k, r in enumerate(R.tolist())]
        json.dump({"meta": meta, "episodes": episodes}, open(os.path.join(args.record_dir, "episodes.json"), "w"), separators=(",", ":"))
        out["recorded"] = {"folder": os.path.basename(os.path.abspath(args.record_dir)), "robots": K}
    json.dump(out, open(args.out, "w"), indent=1)
    print("RESULT", json.dumps(out))
