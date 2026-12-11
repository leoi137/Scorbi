"""The command sampler. See commands.py for what it does and why."""

from collections.abc import Sequence

import torch

from isaaclab.envs.mdp.commands.velocity_command import UniformVelocityCommand

from .commands import ScorbiVelocityCommandCfg


class ScorbiVelocityCommand(UniformVelocityCommand):
    """`UniformVelocityCommand` with only the sampling changed. Standing robots are zeroed by the parent afterwards."""

    cfg: ScorbiVelocityCommandCfg

    def __init__(self, cfg: ScorbiVelocityCommandCfg, env) -> None:
        r = cfg.ranges
        if cfg.heading_command:
            raise ValueError("heading mode recomputes the turn rate every step and would bypass the floor")
        if not 0.0 <= cfg.min_speed < min(-r.lin_vel_x[0], r.lin_vel_x[1], -r.lin_vel_y[0], r.lin_vel_y[1]):
            raise ValueError(f"min_speed {cfg.min_speed} is outside the linear ranges {r.lin_vel_x}, {r.lin_vel_y}")
        if not 0.0 <= cfg.min_turn < min(-r.ang_vel_z[0], r.ang_vel_z[1]):
            raise ValueError(f"min_turn {cfg.min_turn} is outside the turn range {r.ang_vel_z}")
        if cfg.rel_slow_envs and cfg.slow_scale * min(-r.ang_vel_z[0], r.ang_vel_z[1]) <= cfg.min_turn:
            raise ValueError(f"slow_scale {cfg.slow_scale} leaves no turn range above min_turn {cfg.min_turn}")
        super().__init__(cfg, env)
        # What the commands of this episode asked for and how much of it the robot did, for the terrain levels
        # (ground.terrain_levels). Linear speed in units of the range's top, turn rate likewise, so they add up.
        self._lin_top = max(-r.lin_vel_x[0], r.lin_vel_x[1], -r.lin_vel_y[0], r.lin_vel_y[1])
        self._ang_top = max(-r.ang_vel_z[0], r.ang_vel_z[1])
        self.asked = torch.zeros(self.num_envs, device=self.device)
        self.covered = torch.zeros(self.num_envs, device=self.device)

    def _update_metrics(self):
        super()._update_metrics()
        cmd, dt = self.vel_command_b, self._env.step_dt
        lin = torch.linalg.norm(cmd[:, :2], dim=1)
        along = (torch.nan_to_num(self.robot.data.root_lin_vel_b.torch[:, :2], nan=0.0) * cmd[:, :2]).sum(dim=1) / lin.clamp(min=1e-6)
        turn = torch.nan_to_num(self.robot.data.root_ang_vel_b.torch[:, 2], nan=0.0) * torch.sign(cmd[:, 2])
        self.asked += (lin / self._lin_top + cmd[:, 2].abs() / self._ang_top) * dt
        self.covered += (torch.minimum(along.clamp(min=0.0), lin) / self._lin_top + torch.minimum(turn.clamp(min=0.0), cmd[:, 2].abs()) / self._ang_top) * dt

    def reset(self, env_ids: Sequence[int] | None = None):
        extras = super().reset(env_ids)
        ids = slice(None) if env_ids is None else env_ids
        self.asked[ids] = 0.0
        self.covered[ids] = 0.0
        return extras

    def _resample_command(self, env_ids: Sequence[int]) -> None:
        super()._resample_command(env_ids)
        cmd = self.vel_command_b[env_ids]
        n = cmd.shape[0]
        # slow: some robots draw from narrower ranges, so slow commands stay common when the ranges are wide
        scale = torch.ones(n, device=self.device)
        if self.cfg.rel_slow_envs:  # no draw when it is off: the older tasks keep their random numbers
            scale = torch.where(torch.rand(n, device=self.device) < self.cfg.rel_slow_envs, self.cfg.slow_scale, 1.0)
            cmd = cmd * scale[:, None]
        # drive: the planar speed is never between zero and the floor
        speed = torch.linalg.norm(cmd[:, :2], dim=1, keepdim=True)
        forward = torch.tensor([1.0, 0.0], device=self.device).expand(n, 2)
        direction = torch.where(speed > 1e-6, cmd[:, :2] / speed.clamp(min=1e-6), forward)
        linear = direction * speed.clamp(min=self.cfg.min_speed)
        # drive: a small turn rate is a straight walk
        turn = torch.where(cmd[:, 2].abs() < self.cfg.min_turn, torch.zeros_like(cmd[:, 2]), cmd[:, 2])
        # spin: no linear speed, a real turn rate, either way
        spin = torch.rand(n, device=self.device) < self.cfg.rel_spin_envs
        top = torch.where(torch.rand(n, device=self.device) < 0.5, self.cfg.ranges.ang_vel_z[0], self.cfg.ranges.ang_vel_z[1])
        size = self.cfg.min_turn + torch.rand(n, device=self.device) * (top.abs() * scale - self.cfg.min_turn)
        linear = torch.where(spin[:, None], torch.zeros_like(linear), linear)
        turn = torch.where(spin, torch.sign(top) * size, turn)
        if self.cfg.rel_crawl_envs:  # no draw when it is off: the older tasks keep their random numbers
            crawl = torch.rand(n, device=self.device) < self.cfg.rel_crawl_envs
            turning = torch.rand(n, device=self.device) < 1.0 / 3.0
            angle = torch.rand(n, device=self.device) * 2.0 * torch.pi
            lo, hi = self.cfg.crawl_speed
            pace = lo + torch.rand(n, device=self.device) * (hi - lo)
            slow_lin = torch.stack((torch.cos(angle), torch.sin(angle)), dim=1) * (pace * ~turning)[:, None]
            lo, hi = self.cfg.crawl_turn
            slow_turn = torch.where(torch.rand(n, device=self.device) < 0.5, -1.0, 1.0) * (lo + torch.rand(n, device=self.device) * (hi - lo)) * turning
            linear = torch.where(crawl[:, None], slow_lin, linear)
            turn = torch.where(crawl, slow_turn, turn)
        self.vel_command_b[env_ids, :2] = linear
        self.vel_command_b[env_ids, 2] = turn
