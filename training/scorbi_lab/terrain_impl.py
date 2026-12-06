"""The terrain pieces written for Scorbi, and the generator that keeps its mesh. See terrain.py for the configs.

Each piece returns whole-millimetre heights on the tile's grid and where a robot starts: the middle,
on a flat platform at height zero.
"""

import numpy as np

from isaaclab.terrains import TerrainGenerator
from isaaclab.terrains.height_field import hf_terrains
from isaaclab.terrains.height_field.utils import height_field_to_mesh


class KeptTerrainGenerator(TerrainGenerator):
    """`TerrainGenerator`, unchanged, that stays reachable: the terrain importer drops its generator once the mesh is in the scene."""

    last: "KeptTerrainGenerator | None" = None

    def __init__(self, cfg, device: str = "cpu"):
        super().__init__(cfg, device)
        KeptTerrainGenerator.last = self


def _grid(cfg) -> tuple[int, int]:
    return int(round(cfg.size[0] / cfg.horizontal_scale)), int(round(cfg.size[1] / cfg.horizontal_scale))


def _rng(cfg, difficulty: float) -> np.random.Generator:
    return np.random.default_rng([cfg.seed or 0, int(difficulty * 1e6)])


def _level(span: tuple[float, float], difficulty: float) -> float:
    return span[0] + difficulty * (span[1] - span[0])


def _finish(hf: np.ndarray, cfg) -> tuple[np.ndarray, np.ndarray]:
    """Clear the platform in the middle and name it as the start."""
    w, length = hf.shape
    half = max(1, int(round(0.5 * cfg.platform_width / cfg.horizontal_scale)))
    hf[w // 2 - half : w // 2 + half, length // 2 - half : length // 2 + half] = 0
    origin = np.array([(w - 1) * cfg.horizontal_scale / 2, (length - 1) * cfg.horizontal_scale / 2, 0.0])
    return np.rint(hf).astype(np.int16), origin


@height_field_to_mesh
def rough(difficulty: float, cfg) -> tuple[np.ndarray, np.ndarray]:
    cfg.noise_range = (0.0, _level(cfg.top_range, difficulty))
    return hf_terrains.random_uniform_terrain.__wrapped__(difficulty, cfg)


@height_field_to_mesh
def ridges(difficulty: float, cfg) -> tuple[np.ndarray, np.ndarray]:
    w, length = _grid(cfg)
    rng = _rng(cfg, difficulty)
    hs, vs = cfg.horizontal_scale, cfg.vertical_scale
    top = _level(cfg.height_range, difficulty)
    hf = np.zeros((w, length))
    join = np.maximum if cfg.sign > 0 else np.minimum
    for axis, cells in ((0, w), (1, length)):  # across x, then across y: a robot meets them whichever way it walks
        at = rng.uniform(*cfg.spacing_range) / 2
        while at < cells * hs - 0.05:
            height = cfg.sign * rng.uniform(0.5 * top, top) / vs
            first = int(at / hs)
            starts = [first]
            if rng.random() < cfg.double:
                starts.append(first + int(rng.integers(2, 5)))
            for start in starts:
                band = slice(start, start + int(rng.integers(cfg.width_cells[0], cfg.width_cells[1] + 1)))
                if axis == 0:
                    hf[band, :] = join(hf[band, :], height)
                else:
                    hf[:, band] = join(hf[:, band], height)
            at += rng.uniform(*cfg.spacing_range)
    return _finish(hf, cfg)


@height_field_to_mesh
def rugs(difficulty: float, cfg) -> tuple[np.ndarray, np.ndarray]:
    w, length = _grid(cfg)
    rng = _rng(cfg, difficulty)
    hs, vs = cfg.horizontal_scale, cfg.vertical_scale
    top, curl = _level(cfg.height_range, difficulty), _level(cfg.curl_range, difficulty)
    reach = max(2, int(round(cfg.curl_reach / hs)))
    hf = np.zeros((w, length))
    for _ in range(cfg.count):
        sx, sy = (max(2, int(s / hs)) for s in rng.uniform(*cfg.size_range, size=2))
        x0, y0 = int(rng.integers(0, max(1, w - sx))), int(rng.integers(0, max(1, length - sy)))
        height = rng.uniform(0.5 * top, top) / vs
        hf[x0 : x0 + sx, y0 : y0 + sy] = height  # a later rug lies on an earlier one's place, not on top of it
        if rng.random() < 0.5 and sx > reach and sy > reach:
            # the corner lifts: its tip is `curl` above the floor (never under the rug), back to the rug's height `reach` along either edge
            i, j = np.meshgrid(np.arange(reach), np.arange(reach), indexing="ij")
            wedge = height + max(curl / vs - height, 0.0) * np.clip(1.0 - (i + j) / reach, 0.0, 1.0)
            if rng.random() < 0.5:
                wedge, xs = wedge[::-1], slice(x0 + sx - reach, x0 + sx)
            else:
                xs = slice(x0, x0 + reach)
            if rng.random() < 0.5:
                wedge, ys = wedge[:, ::-1], slice(y0 + sy - reach, y0 + sy)
            else:
                ys = slice(y0, y0 + reach)
            hf[xs, ys] = wedge[: hf[xs, ys].shape[0], : hf[xs, ys].shape[1]]
    return _finish(hf, cfg)


@height_field_to_mesh
def clutter(difficulty: float, cfg) -> tuple[np.ndarray, np.ndarray]:
    w, length = _grid(cfg)
    rng = _rng(cfg, difficulty)
    hs, vs = cfg.horizontal_scale, cfg.vertical_scale
    top = _level(cfg.height_range, difficulty)
    hf = np.zeros((w, length))
    for _ in range(int(round(_level(cfg.count_range, difficulty)))):
        sx, sy = (max(1, int(round(s / hs))) for s in rng.uniform(*cfg.width_range, size=2))
        x0, y0 = int(rng.integers(0, max(1, w - sx))), int(rng.integers(0, max(1, length - sy)))
        hf[x0 : x0 + sx, y0 : y0 + sy] = rng.uniform(0.5 * top, top) / vs
    return _finish(hf, cfg)
