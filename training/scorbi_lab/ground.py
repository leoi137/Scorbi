"""The ground's height at any point, and what the critic is told about the ground.

The simulator collides with a height field it makes from the generated mesh. `Ground` is this
file's own copy of those heights: rays cast straight down on the same mesh once, on a grid of the
terrain's cell size, then looked up with bilinear interpolation. It is not the simulator's own
array; check_terrain.py compares the two (resting feet against the looked-up ground).

On a plane there is no `Ground`, and the floor is each robot's origin height, as before.
"""

import numpy as np
import torch

from isaaclab.managers import SceneEntityCfg

from .robot import MODEL, STAND_HEIGHT

WEIGHT = MODEL["mass"] * 9.81
ROBOT = SceneEntityCfg("robot")


class Ground:
    def __init__(self, mesh, cell: float, device: str):
        from isaaclab.utils.warp import convert_to_warp_mesh, raycast_mesh

        low, high = np.asarray(mesh.bounds[0], dtype=np.float64), np.asarray(mesh.bounds[1], dtype=np.float64)
        self.cell = float(cell)
        # a little off the mesh's own grid lines: a ray down an edge between two triangles can miss both
        self.x0, self.y0 = float(low[0]) + 0.37 * cell, float(low[1]) + 0.41 * cell
        self.nx, self.ny = int((high[0] - low[0]) / cell), int((high[1] - low[1]) / cell)
        wp_mesh = convert_to_warp_mesh(np.asarray(mesh.vertices), np.asarray(mesh.faces), device)
        ys = self.y0 + self.cell * torch.arange(self.ny, device=device)
        down = torch.tensor([0.0, 0.0, -1.0], device=device)
        heights = torch.empty(self.nx, self.ny, device=device)
        for i0 in range(0, self.nx, 256):
            xs = self.x0 + self.cell * torch.arange(i0, min(i0 + 256, self.nx), device=device)
            starts = torch.stack(torch.meshgrid(xs, ys, indexing="ij") + (torch.full((len(xs), self.ny), float(high[2]) + 1.0, device=device),), dim=-1)
            heights[i0 : i0 + len(xs)] = raycast_mesh(starts, down.expand_as(starts), wp_mesh)[0][..., 2]
        self.missed = int((~torch.isfinite(heights)).sum())
        self.heights = torch.nan_to_num(heights, nan=0.0, posinf=0.0, neginf=0.0)

    def height(self, xy: torch.Tensor) -> torch.Tensor:
        """Ground height [m] at world points `xy` (..., 2)."""
        xy = torch.nan_to_num(xy, nan=0.0, posinf=0.0, neginf=0.0)
        u = ((xy[..., 0] - self.x0) / self.cell).clamp(0.0, self.nx - 1.001)
        v = ((xy[..., 1] - self.y0) / self.cell).clamp(0.0, self.ny - 1.001)
        i, j = u.floor().long(), v.floor().long()
        fu, fv = u - i, v - j
        h = self.heights
        return h[i, j] * (1 - fu) * (1 - fv) + h[i + 1, j] * fu * (1 - fv) + h[i, j + 1] * (1 - fu) * fv + h[i + 1, j + 1] * fu * fv


def ground(env) -> Ground | None:
    """The ground of this environment's terrain, built on first use; None on a plane."""
    if not hasattr(env, "_scorbi_ground"):
        env._scorbi_ground = None
        if env.scene.cfg.terrain.terrain_type == "generator":
            from .terrain_impl import KeptTerrainGenerator

            generator = KeptTerrainGenerator.last
            assert generator is not None, "the terrain was not made by KeptTerrainGeneratorCfg (terrain.py)"
            env._scorbi_ground = Ground(generator.terrain_mesh, generator.cfg.horizontal_scale, env.device)
    return env._scorbi_ground


def floor_under(env, xy: torch.Tensor) -> torch.Tensor:
    """Floor height [m] under each robot's point `xy` (num_envs, 2): the terrain's, or the robot's origin height on a plane."""
    g = ground(env)
    return env.scene.env_origins[:, 2] if g is None else g.height(xy)


def height_above_ground(env, asset_cfg: SceneEntityCfg = ROBOT) -> torch.Tensor:
    """The base's height over the ground straight under it [m]. On a plane this is its world height, as the flat critic had."""
    pos = torch.nan_to_num(env.scene[asset_cfg.name].data.root_link_pos_w.torch, nan=0.0)
    return (pos[:, 2] - floor_under(env, pos[:, :2])).unsqueeze(1)


def scan_points(half: tuple[float, float], step: float, device) -> torch.Tensor:
    xs = torch.arange(-half[0], half[0] + 1e-6, step, device=device)
    ys = torch.arange(-half[1], half[1] + 1e-6, step, device=device)
    return torch.stack(torch.meshgrid(xs, ys, indexing="ij"), dim=-1).reshape(-1, 2)


def ground_scan(env, half: tuple[float, float] = (0.18, 0.15), step: float = 0.03, unit: float = 0.02, asset_cfg: SceneEntityCfg = ROBOT) -> torch.Tensor:
    """Ground heights around the body, for the critic only: 13 x 11 points every 30 mm, turned with the body's heading.

    Each is (ground height - base height + standing height) in units of 20 mm, so it is zero for a
    robot standing on a plane, and held to -5..5. The units make it about the size of the other
    inputs without a learnt scale (train.py, `start_from`).
    """
    data = env.scene[asset_cfg.name].data
    pos = torch.nan_to_num(data.root_link_pos_w.torch, nan=0.0)
    g = ground(env)
    local = scan_points(half, step, pos.device)
    if g is None:
        floor = env.scene.env_origins[:, 2:3].expand(-1, local.shape[0])
    else:
        yaw = torch.nan_to_num(data.heading_w.torch, nan=0.0)
        cos, sin = torch.cos(yaw)[:, None], torch.sin(yaw)[:, None]
        world = torch.stack([pos[:, 0:1] + cos * local[:, 0] - sin * local[:, 1], pos[:, 1:2] + sin * local[:, 0] + cos * local[:, 1]], dim=-1)
        floor = g.height(world)
    return ((floor - pos[:, 2:3] + STAND_HEIGHT) / unit).clamp(-5.0, 5.0)


def foot_forces(env, sensor_cfg: SceneEntityCfg) -> torch.Tensor:
    """How hard each foot presses, as a share of the robot's weight, held to 0..3."""
    forces = env.scene.sensors[sensor_cfg.name].data.net_forces_w_history.torch[:, 0, sensor_cfg.body_ids]
    return torch.nan_to_num(forces.norm(dim=-1) / WEIGHT, nan=0.0).clamp(max=3.0)


def foot_grip(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """Each foot's friction coefficient, read from the simulator's own storage (Newton has one per shape)."""
    asset = env.scene[asset_cfg.name]
    if getattr(foot_grip, "_env", None) is not env:
        view = asset._root_view
        foot_grip._binding = view.get_attribute("shape_material_mu", env.sim.physics_manager.get_model())[:, 0]
        import warp as wp
        from newton import GeoType

        # a foot body has two shapes, the ball that collides and the drawn mesh, and each gets its own friction: read the ball's
        model = env.sim.physics_manager.get_model()
        kinds = wp.to_torch(view.get_attribute("shape_type", model)[:, 0])[0]
        shapes = [[s for s in view.body_shapes[b] if int(kinds[s]) == int(GeoType.SPHERE)] for b in asset.map_body_ids_to_backend(asset_cfg.body_ids)]
        assert all(len(s) == 1 for s in shapes), f"a foot does not have exactly one ball: {shapes}, kinds {kinds.tolist()}"
        foot_grip._shapes = torch.tensor([s[0] for s in shapes], dtype=torch.long, device=env.device)
        foot_grip._env = env
    import warp as wp

    return wp.to_torch(foot_grip._binding)[:, foot_grip._shapes].to(env.device)


def terrain_levels(env, env_ids, up: float = 0.7, down: float = 0.4, command_name: str = "base_velocity") -> torch.Tensor:
    """Harder ground for a robot that did what it was told, easier ground for one that fell or did not.

    Isaac Lab's own rule moves a robot up once it is half a tile from its start, which one told to
    stand or to spin never is. Here an episode that ran at least half its length without a fall moves
    up when the robot covered `up` of what its commands asked for (commands_impl.py: along the
    commanded direction, and turning the commanded way); told to stand, not falling is the test. A
    fall, or under `down` of what was asked, moves it down.
    """
    term = env.command_manager.get_term(command_name)
    fell = env.termination_manager.terminated[env_ids]
    asked, covered = term.asked[env_ids], term.covered[env_ids]
    share = torch.where(asked > 0.05, covered / asked.clamp(min=1e-6), torch.ones_like(asked))
    long = env.episode_length_buf[env_ids] > 0.5 * env.max_episode_length
    move_up = ~fell & long & (share > up)
    move_down = (fell | (long & (share < down))) & ~move_up
    env.scene.terrain.update_env_origins(env_ids, move_up, move_down)
    return torch.mean(env.scene.terrain.terrain_levels.float())
