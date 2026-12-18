#!/usr/bin/env python3
"""The sit's test (research 0076): told to stand, sit, stand, sit, stand, does the robot do each?

    cd /workspace/isaaclab && uv run python <training>/tools/check_sit.py --run logs/rsl_rl/scorbi_flat/<run> --out x.json --record_dir tries/

Every robot starts as the task starts it (6 in 10 standing, the others let go turned any way and left to lie for 1 s)
and is told PHASES in turn. No noise on what it measures, the policy's mean action.

  standing   the get-up's: up within 15 degrees and the origin at 85% of the standing height or more
  sitting    up within 15 degrees and the origin under 53 mm (the belly is on the floor at about 45)

For each phase: the share in the posture on every step from 1.5 to 2 s after being told, the share in it for the
whole last second, the time to it, and over that last second the torques' squares summed, the body's height and the
fastest joint. Writes one JSON object and prints it after the word RESULT; --record_dir keeps poses for render.py.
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
from scorbi_lab import getup, sit  # noqa: E402
from scorbi_lab.grab import all_torque  # noqa: E402
from scorbi_lab.robot import JOINTS, LEG_JOINTS, MOTOR, STAND  # noqa: E402


PHASES = [("stand", 4.0), ("sit", 3.0), ("stand", 3.0), ("sit", 3.0), ("stand", 3.0)]  # what every robot is told, and for how long [s]

parser = argparse.ArgumentParser()
parser.add_argument("--task", default="Scorbi-Sit")
parser.add_argument("--run", required=True)
parser.add_argument("--iteration", default="last")
parser.add_argument("--num_envs", type=int, default=1024)
parser.add_argument("--out", required=True)
parser.add_argument("--record_dir", default=None)
parser.add_argument("--record", type=int, default=64)
parser.add_argument("--cone", default=None, help="the friction cone in place of the task's: pyramidal or elliptic")
parser.add_argument("--impratio", type=float, default=None)
parser.add_argument("--late", default=None, help="for a task with late joint readings (the -Real tasks): the share of robots that read late / by how many control steps, as 1.0/5 for every robot 0.1 s late. Without it, the task's own (half, one step)")
parser.add_argument("--claw_stop", type=float, default=None, help="for Scorbi-Sit-Tidy-Close-Held: every robot's claw is stopped at this angle [rad], such as -0.05 for the website's block. Without it no robot's claw is stopped")
add_launcher_args(parser)
parser.set_defaults(device=None, visualizer=["newton_gl"])
args, hydra_args = setup_preset_cli(parser, sys.argv[1:])
sys.argv = [sys.argv[0]] + hydra_args
TASK = args.task

env_cfg, agent_cfg = resolve_task_config(TASK, "rsl_rl_cfg_entry_point")
env_cfg.scene.num_envs = args.num_envs
env_cfg.seed = 0
env_cfg.observations.policy.enable_corruption = False
env_cfg.episode_length_s = 1000.0
env_cfg.events.flip_posture = None  # the test says what is told
env_cfg.events.reset_posture.params = {"share": 0.0}
if hasattr(env_cfg.actions.joint_pos, "stops"):  # the test says what is in the claw: nothing, or the same for every robot
    env_cfg.actions.joint_pos.share = 0.0 if args.claw_stop is None else 1.0
    if args.claw_stop is not None:
        env_cfg.actions.joint_pos.stops = (args.claw_stop, args.claw_stop)
    env_cfg.events.item_in_claw = None
if args.late:
    from scorbi_lab.real import set_late

    set_late(env_cfg, args.late)
if args.cone:
    env_cfg.sim.physics.solver_cfg.cone = args.cone
if args.impratio is not None:
    env_cfg.sim.physics.solver_cfg.impratio = args.impratio
HOLD = int(round(getattr(env_cfg.actions.joint_pos, "hold_s", 0.0) / 0.02))
ENDS, t0 = [], HOLD
for _, seconds in PHASES:
    t0 += int(round(seconds / 0.02))
    ENDS.append(t0)
STEPS = ENDS[-1]
out = {"task": TASK, "late": args.late, "claw_stopped_at_rad": args.claw_stop, "num_envs": args.num_envs, "phases": [{"told": k, "seconds": v} for k, v in PHASES], "let_lie_seconds": HOLD * 0.02,
       "cone": env_cfg.sim.physics.solver_cfg.cone, "impratio": env_cfg.sim.physics.solver_cfg.impratio}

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
    stance = torch.tensor([STAND[j] for j in LEG_JOINTS], device=device)
    identity = d.default_root_pose.torch[0, 3:7].tolist()
    quat_order = "xyzw" if abs(identity[3]) > 0.5 else "wxyz"
    K = min(args.record, N) if args.record_dir else 0
    z = lambda *shape: torch.zeros(*shape, device=device)  # noqa: E731
    nan = lambda *shape: torch.full(shape, float("nan"), device=device)  # noqa: E731
    R = torch.arange(K, device=device) * (N // max(K, 1))
    rec = {"root_pos": nan(STEPS + 1, K, 3), "root_quat": nan(STEPS + 1, K, 4), "joint_pos": nan(STEPS + 1, K, len(JOINTS))}
    alive = torch.ones(N, dtype=torch.bool, device=device)
    P = len(PHASES)
    run_now = z(N)  # control steps in a row in the posture told
    first = torch.full((P, N), -1.0, device=device)  # s from being told to the start of the first unbroken 0.2 s in that posture
    in_2s = torch.ones(P, N, dtype=torch.bool, device=device)  # in the posture on every step from 1.5 s to 2 s after being told
    at_end = torch.ones(P, N, dtype=torch.bool, device=device)  # and on every step of the phase's last second
    torque, torque_n, height, fastest = z(P, N), z(P, N), z(P, N), z(P, N)
    off, peak = z(P, N), z(P, N)  # the leg joint furthest from the walk's stance over the last second [rad]; the fastest joint in the whole phase [rad/s]
    AT = (15, 30, 50, 100)  # control steps after being told: 0.3, 0.6, 1 and 2 s
    off_hand, off_at = torch.full((P, N), -1.0, device=device), nan(len(AT), P, N)  # the leg joint furthest from the walk's stance once the robot has stood for 0.3 s (where the website gives the legs to the walk), and at those times after being told [rad]
    started_up = None

    def record(t: int) -> None:
        if K:
            a = alive[R]
            rec["root_pos"][t, a] = (d.root_link_pos_w.torch - origin)[R][a]
            rec["root_quat"][t, a] = d.root_link_quat_w.torch[R][a]
            rec["joint_pos"][t, a] = d.joint_pos.torch[R][:, order][a]

    with torch.inference_mode():
        obs = env.get_observations()
        record(0)
        phase, begun = 0, HOLD
        for t in range(1, STEPS + 1):
            if t > ENDS[phase]:
                phase, begun, run_now = phase + 1, ENDS[phase], z(N)
            sit.sit(u)[:] = 1.0 if PHASES[phase][0] == "sit" else 0.0
            obs, _, _, _ = env.step(policy(obs))
            done = u.termination_manager.dones.clone()
            alive &= ~done
            if t == max(HOLD, 1):
                started_up = -torch.nan_to_num(d.projected_gravity_b.torch, nan=0.0)[:, 2] > 0.5
            ok = alive & (sit.is_sat(u) if PHASES[phase][0] == "sit" else getup.standing(u)) & (t > HOLD)
            run_now = (run_now + 1) * ok
            off_now = (torch.nan_to_num(d.joint_pos.torch, nan=0.0)[:, legs] - stance).abs().amax(dim=1)
            hand = (run_now >= 15) & (off_hand[phase] < 0)
            off_hand[phase, hand] = off_now[hand]
            new = (run_now >= 10) & (first[phase] < 0)
            first[phase, new] = (t - 9 - begun) * 0.02
            speed = torch.nan_to_num(d.joint_vel.torch, nan=0.0).abs().amax(dim=1)
            if t > HOLD:
                peak[phase] = torch.maximum(peak[phase], speed * alive)
            since = t - begun
            if since in AT:
                off_at[AT.index(since), phase] = torch.where(alive, off_now, torch.full_like(off_now, float("nan")))
            if 75 < since <= 100:
                in_2s[phase] &= ok
            if t > ENDS[phase] - 50:
                at_end[phase] &= ok
                torque[phase] += all_torque(u) * ok
                torque_n[phase] += ok
                height[phase] += getup.base_height(u) * ok
                off[phase] += (torch.nan_to_num(d.joint_pos.torch, nan=0.0)[:, legs] - stance).abs().amax(dim=1) * ok
                fastest[phase] = torch.maximum(fastest[phase], torch.nan_to_num(d.joint_vel.torch, nan=0.0).abs().amax(dim=1) * ok)
            record(t)

    share = lambda mask: round(float(mask.float().mean()), 4) if mask.numel() else None  # noqa: E731
    everyone = torch.ones_like(alive)

    def stance_soon(p: int, mask: torch.Tensor) -> dict:
        if PHASES[p][0] != "stand":
            return {}
        h = off_hand[p][mask & (off_hand[p] >= 0)]
        return {"once_it_has_stood_0.3_s_where_the_website_gives_the_legs_to_the_walk": {
                    "robots": int(h.numel()), "leg_joint_furthest_from_the_walks_stance_rad_median": round(float(h.median()), 3), "mean": round(float(h.mean()), 3),
                    "every_leg_joint_within_0.1_rad": share(h < 0.1), "furthest_over_0.14_rad": share(h > 0.14)} if h.numel() else None,
                "every_leg_joint_within_0.1_rad_by_seconds_after_told": {f"{k * 0.02:g}": share(off_at[i, p][mask & torch.isfinite(off_at[i, p])] < 0.1) for i, k in enumerate(AT)}}

    def result(p: int, mask: torch.Tensor) -> dict:
        got = mask & (first[p] >= 0)
        n = torque_n[p].clamp(min=1)
        held = mask & at_end[p]
        return {"told": PHASES[p][0], "robots": int(mask.sum()), "in_the_posture_at_2s": share(in_2s[p][mask]), "in_it_for_the_last_second": share(at_end[p][mask]),
                "seconds_to_it_mean": round(float(first[p][got].mean()), 2) if got.any() else None,
                "torque_squares_summed_mean": round(float((torque[p] / n)[held].mean()), 4) if held.any() else None,
                "body_height_mm_mean": round(float((height[p] / n)[held].mean()) * 1000, 1) if held.any() else None,
                "fastest_joint_rad_s_mean": round(float(fastest[p][held].mean()), 2) if held.any() else None,
                "leg_joint_furthest_from_the_walks_stance_rad_mean": round(float((off[p] / n)[held].mean()), 3) if held.any() else None,
                "every_leg_joint_within_0.1_rad_of_the_walks_stance": share((off[p] / n)[held] < 0.1) if held.any() else None,
                "fastest_joint_in_the_whole_phase_rad_s_mean": round(float(peak[p][mask].mean()), 1) if mask.any() else None,
                "robots_with_a_joint_over_the_servos_speed": share(peak[p][mask] > MOTOR["velocity"]), **stance_soon(p, mask)}

    out.update(phases_result=[result(p, everyone) for p in range(P)],
               first_stand_by_start={"standing": result(0, started_up), "let_go_turned_over_or_on_its_side": result(0, ~started_up)},
               lost_by_the_simulator=share(~alive), joint_speeds_are_read_every_s=0.02, stand_height_mm=round(getup.STAND_HEIGHT * 1000, 1), sitting_is_under_mm=round(sit.SAT * 1000, 1))
    if K:
        os.makedirs(args.record_dir, exist_ok=True)
        pos = rec["root_pos"].cpu().numpy()
        length = np.isfinite(pos[:, :, 0]).sum(axis=0) - 1
        np.savez_compressed(os.path.join(args.record_dir, "poses.npz"), length=length, **{k: v.cpu().numpy() for k, v in rec.items()})
        meta = {"rate_hz": 50, "steps": STEPS, "joints": JOINTS, "quat_order": quat_order, "task": TASK, "run": out.get("run"), "iteration": out.get("iteration"),
                "told": [{"told": k, "from_s": round((HOLD if p == 0 else ENDS[p - 1]) * 0.02, 2), "to_s": round(ENDS[p] * 0.02, 2)} for p, (k, _) in enumerate(PHASES)],
                "channels": {"root_pos": "metres; x and y from the robot's origin, z above the floor", "length": "the last step with a pose"}}
        episodes = [{"episode": k, "robot": r, "started": "standing" if bool(started_up[r]) else "let go turned over or on its side",
                     "did_each_phase": [bool(at_end[p][r]) for p in range(P)], "seconds_to_each": [round(float(first[p][r]), 2) if float(first[p][r]) >= 0 else None for p in range(P)],
                     "seconds": round(float(length[k]) * 0.02, 2)} for k, r in enumerate(R.tolist())]
        json.dump({"meta": meta, "episodes": episodes}, open(os.path.join(args.record_dir, "episodes.json"), "w"), separators=(",", ":"))
        out["recorded"] = {"folder": os.path.basename(os.path.abspath(args.record_dir)), "robots": K}
    json.dump(out, open(args.out, "w"), indent=1)
    print("RESULT", json.dumps(out))
