"""Ground that is not flat.

Scorbi is 72 mm tall with 13.5 mm feet, about a fifth of the robots Isaac Lab's stock terrain is
sized for, so everything here is small: cells of 10 to 25 mm, heights in millimetres, tiles of 2 to 3 m.

`check_terrain` is the ground of the Block 0 checks (research 0036): one kind per call, so a failure
names its shape. The training ground is built from the same pieces once the checks pass.
"""

import isaaclab.terrains as terrain_gen
from isaaclab.terrains import TerrainGeneratorCfg

VERTICAL_SCALE = 0.001
"""Heights are stored in whole millimetres."""

KINDS = ("rough", "bumps", "slope", "wave", "mix", "pit")


def _pieces(cell: float) -> dict:
    hf = dict(horizontal_scale=cell, vertical_scale=VERTICAL_SCALE, border_width=0.0)
    return {
        # random heights of 0 to 20 mm drawn every 50 mm and smoothed down to the cell size
        "rough": terrain_gen.HfRandomUniformTerrainCfg(noise_range=(0.0, 0.02), noise_step=0.001, downsampled_scale=max(0.05, cell), **hf),
        # 40 flat-topped blocks of 5 to 30 mm, 50 to 300 mm across: thresholds, books, rug edges
        "bumps": terrain_gen.HfDiscreteObstaclesTerrainCfg(
            obstacle_height_mode="fixed", obstacle_width_range=(0.05, 0.3), obstacle_height_range=(0.005, 0.03), num_obstacles=40, platform_width=0.4, **hf
        ),
        # up to 20 degrees, falling away from a 0.4 m platform
        "slope": terrain_gen.HfPyramidSlopedTerrainCfg(slope_range=(0.0, 0.36), platform_width=0.4, **hf),
        "wave": terrain_gen.HfWaveTerrainCfg(amplitude_range=(0.0, 0.015), num_waves=6, **hf),
    }


def check_terrain(kind: str, cell: float, tile: float, rows: int, cols: int, heightfield: bool = True) -> TerrainGeneratorCfg:
    """One kind of ground on `rows` x `cols` tiles of `tile` m, on a grid of `cell` m.

    `heightfield` False keeps the ground a triangle mesh in the simulator; True lets Newton turn it
    into a height field (every piece has to ask for it, or none does).
    """
    assert kind in KINDS, kind
    pieces = _pieces(cell)
    if kind == "pit":
        # a 20 mm pit with a 0.6 m floor: the robot starts on the pit's floor. If the simulator collided
        # with the ground's convex hull, the floor would be 20 mm higher than the mesh says.
        chosen = {"pit": terrain_gen.MeshPitTerrainCfg(pit_depth_range=(0.02, 0.02), platform_width=0.6)}
    elif kind == "mix":
        chosen = pieces
    else:
        chosen = {kind: pieces[kind]}
    for piece in chosen.values():
        piece.proportion = 1.0 / len(chosen)
        piece.convert_to_heightfield = heightfield
    return TerrainGeneratorCfg(
        size=(tile, tile),
        border_width=1.0,
        num_rows=rows,
        num_cols=cols,
        horizontal_scale=cell,
        vertical_scale=VERTICAL_SCALE,
        slope_threshold=0.75,
        use_cache=False,
        seed=0,
        sub_terrains=chosen,
    )
