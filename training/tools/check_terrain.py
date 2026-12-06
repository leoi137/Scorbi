#!/usr/bin/env python3
"""Block 0 (research 0036): does the simulator stay stable on ground with a fine grid?

    cd /workspace/isaaclab && uv run python /workspace/Scorbi/training/tools/check_terrain.py \
        --kind mix --cell 0.015 --tile 2 --num_envs 1024 --driver policy --run /workspace/ckpt/remote_a --out x.json

One kind of ground (scorbi_lab/terrain.py), one grid size, one driver. The task is the remote-control
walk's with its disturbances off and every robot told to walk forward at 0.18 m/s (0.4 mph).

  --driver zero    every action zero: the robot holds its stance
  --driver random  actions drawn from -1 to 1 on every control step
  --driver policy  a trained walk (--run, --iteration)
  --kind flat      the plane every earlier run used: the same day's speed and fall count to compare with
  --kind pit       the robot starts on the floor of a 20 mm pit: is the ground its true shape?

Writes one JSON object and prints it after the word RESULT. It reports; the pass lines are in the note.
"""
import argparse
import contextlib
import json
import math
import os
import sys
import time

import warp as wp

wp.config.enable_backward = False

import torch  # noqa: E402

from isaaclab.app import add_launcher_args, launch_simulation  # noqa: E402

import isaaclab_tasks  # noqa: E402,F401
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper  # noqa: E402
from isaaclab_tasks.utils import resolve_task_config, setup_preset_cli  # noqa: E402

import scorbi_lab  # noqa: E402,F401
from scorbi_lab.robot import STAND_HEIGHT  # noqa: E402
from scorbi_lab.terrain import KINDS, check_terrain  # noqa: E402

TASK = "Scorbi-Velocity-Flat-Remote"
FORWARD = 0.18  # m/s, 0.4 mph: the terrain battery's command
WARM_UP = 50  # control steps left out of the timing and the averages

parser = argparse.ArgumentParser()
parser.add_argument("--kind", required=True, choices=("flat",) + KINDS)
parser.add_argument("--cell", type=float, default=0.015)
parser.add_argument("--tile", type=float, default=2.0)
parser.add_argument("--rows", type=int, default=10)
parser.add_argument("--cols", type=int, default=10)
parser.add_argument("--collider", default="hf", choices=["hf", "mesh"], help="hf: Newton turns the ground into a height field; mesh: it stays triangles")
parser.add_argument("--contacts", default="mujoco", choices=["mujoco", "newton"], help="whose collision detection: MuJoCo-Warp's (every earlier run) or Newton's pipeline (Isaac Lab's rough-ground preset)")
parser.add_argument("--substeps", type=int, default=1)
parser.add_argument("--njmax", type=int, default=None)
parser.add_argument("--nconmax", type=int, default=None)
parser.add_argument("--driver", required=True, choices=["zero", "random", "policy"])
parser.add_argument("--run", default=None)
parser.add_argument("--iteration", default="last")
parser.add_argument("--seconds", type=float, default=20.0)
parser.add_argument("--num_envs", type=int, default=1024)
parser.add_argument("--out", required=True)
add_launcher_args(parser)
parser.set_defaults(device=None, visualizer=["newton_gl"])
args, hydra_args = setup_preset_cli(parser, sys.argv[1:])
sys.argv = [sys.argv[0]] + hydra_args
assert (args.driver == "policy") == bool(args.run), "--driver policy needs --run, and only it"
STEPS = int(round(args.seconds / 0.02))

env_cfg, agent_cfg = resolve_task_config(TASK, "rsl_rl_cfg_entry_point")
env_cfg.scene.num_envs = args.num_envs
env_cfg.seed = 0
env_cfg.observations.policy.enable_corruption = False
for name, event in list(vars(env_cfg.events).items()):  # the nominal robot: no shoves, masses, gains or friction
    if getattr(event, "mode", None) in ("interval", "startup"):
        setattr(env_cfg.events, name, None)
action_cfg = env_cfg.actions.joint_pos
action_cfg.arm_poses, action_cfg.handoff_every_s, action_cfg.delay_steps, action_cfg.zero_offset = None, 0.0, 0, 0.0
env_cfg.commands.base_velocity.resampling_time_range = (1.0e6, 1.0e6)
env_cfg.commands.base_velocity.rel_standing_envs = 0.0
env_cfg.episode_length_s = 1000.0
if args.kind == "pit":  # a still test, as the oracle's: no scatter, so every robot starts at the middle of the pit's floor
    env_cfg.events.reset_base.params["pose_range"] = {}
    env_cfg.events.reset_base.params["velocity_range"] = {}
    env_cfg.events.reset_robot_joints.params["position_range"] = (0.0, 0.0)
if args.kind != "flat":
    env_cfg.scene.terrain.terrain_type = "generator"
    env_cfg.scene.terrain.terrain_generator = check_terrain(args.kind, args.cell, args.tile, args.rows, args.cols, heightfield=args.collider == "hf")
    env_cfg.scene.terrain.max_init_terrain_level = None
solver = env_cfg.sim.physics.solver_cfg
if args.contacts == "newton":
    from isaaclab_newton.physics import NewtonCollisionPipelineCfg, NewtonShapeCfg

    solver.use_mujoco_contacts = False
    env_cfg.sim.physics.collision_cfg = NewtonCollisionPipelineCfg(max_triangle_pairs=2_500_000)
    env_cfg.sim.physics.default_shape_cfg = NewtonShapeCfg(margin=0.0, ke=160000.0, kd=1100.0)  # the rough-ground preset's
env_cfg.sim.physics.num_substeps = args.substeps
if args.njmax:
    solver.njmax = args.njmax
if args.nconmax:
    solver.nconmax = args.nconmax

out = {k: getattr(args, k) for k in ("kind", "cell", "tile", "rows", "cols", "collider", "contacts", "substeps", "driver", "seconds", "num_envs")}
out["njmax"], out["nconmax"] = solver.njmax, solver.nconmax

t_build = time.time()
with launch_simulation(env_cfg, args), contextlib.ExitStack() as cleanup:
    import gymnasium as gym
    from isaaclab_rl.entrypoints.backends.train_rsl_rl import check_rsl_rl_version, create_rsl_rl_runner, handle_deprecated_rsl_rl_cfg

    env = gym.make(TASK, cfg=env_cfg)
    cleanup.callback(env.close)
    env = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    u = env.unwrapped
    device = u.device
    d = u.scene["robot"].data
    term = u.command_manager.get_term("base_velocity")
    N = u.num_envs
    out["build_seconds"] = round(time.time() - t_build, 1)

    policy = None
    if args.run:
        run = os.path.abspath(args.run)
        saved = [c["iteration"] for c in json.load(open(os.path.join(run, "scorbi", "checkpoints.json")))]
        iteration = saved[-1] if args.iteration == "last" else int(args.iteration)
        agent_cfg = handle_deprecated_rsl_rl_cfg(agent_cfg, check_rsl_rl_version())
        runner = create_rsl_rl_runner(env, agent_cfg)
        runner.load(os.path.join(run, "scorbi", f"ckpt_{iteration}.pt"))
        policy = runner.get_inference_policy(device=device)
        out["run"], out["iteration"] = os.path.basename(run), iteration

    commands = torch.zeros(N, 3, device=device)
    if args.driver != "zero" and args.kind != "pit":
        commands[:, 0] = FORWARD
    generator = torch.Generator(device=device).manual_seed(0)

    def command() -> None:
        term.vel_command_b[:] = commands
        term.is_standing_env[:] = False

    falls = 0
    not_finite = torch.zeros(N, dtype=torch.bool, device=device)
    top = torch.full((N,), -1.0, device=device)  # highest the base got above its tile's origin [m]
    fastest_up = torch.zeros(N, device=device)
    speed_sum, height_sum, counted = torch.zeros(N, device=device), torch.zeros(N, device=device), 0
    with torch.inference_mode():
        obs = env.get_observations()
        command()
        obs = env.get_observations()
        for t in range(1, STEPS + 1):
            if t == WARM_UP + 1:
                t0 = time.time()
            if policy is not None:
                actions = policy(obs)
            elif args.driver == "random":
                actions = 2 * torch.rand(N, env.num_actions, device=device, generator=generator) - 1
            else:
                actions = torch.zeros(N, env.num_actions, device=device)
            command()
            obs, _, _, _ = env.step(actions)
            command()
            pos, vel = d.root_link_pos_w.torch, d.root_lin_vel_w.torch
            bad = ~torch.isfinite(pos).all(dim=1) | ~torch.isfinite(d.joint_pos.torch).all(dim=1)
            not_finite |= bad
            height = torch.nan_to_num(pos[:, 2] - u.scene.env_origins[:, 2], nan=0.0)
            top = torch.maximum(top, height)
            fastest_up = torch.maximum(fastest_up, torch.nan_to_num(vel[:, 2], nan=0.0))
            falls += int(u.termination_manager.terminated.sum())
            if t > WARM_UP:
                speed_sum += torch.nan_to_num(d.root_lin_vel_b.torch[:, 0], nan=0.0)
                height_sum += height
                counted += 1
    wall = time.time() - t0
    minutes = N * STEPS * 0.02 / 60.0
    height_mean = height_sum / counted
    out.update(
        robot_steps_per_second=round(N * (STEPS - WARM_UP) / wall),
        not_finite_robots=int(not_finite.sum()),
        thrown_above_250mm=int((top > 0.25).sum()),
        highest_base_mm=round(float(top.max()) * 1000, 1),
        fastest_upward_m_s=round(float(fastest_up.max()), 2),
        falls=falls,
        falls_per_robot_minute=round(falls / minutes, 3),
        forward_speed_mean_m_s=round(float((speed_sum / counted).mean()), 4),
        forward_told_m_s=float(commands[0, 0]),
        base_height_mean_mm=round(float(height_mean.mean()) * 1000, 2),
        base_height_min_max_mm=[round(float(height_mean.min()) * 1000, 2), round(float(height_mean.max()) * 1000, 2)],
        stand_height_mm=round(STAND_HEIGHT * 1000, 2),
        gpu_memory_mb=round(torch.cuda.max_memory_allocated() / 1e6) if torch.cuda.is_available() else None,
    )
    json.dump(out, open(args.out, "w"), indent=1)
    print("RESULT", json.dumps(out))
