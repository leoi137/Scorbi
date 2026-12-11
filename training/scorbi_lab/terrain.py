"""Ground that is not flat.

Scorbi is 72 mm tall with 13.5 mm feet, about a fifth of the robots Isaac Lab's stock terrain is
sized for, so everything here is small: cells of 15 mm, heights in millimetres, tiles of 2.1 m.

Every piece is a height field, because only then does Newton collide with the ground as a height
field (every piece has to ask for it), which is its true shape and the fastest (research 0037). So
nothing here has an overhang or moves: no ceiling, no loose rug, no rolling toy.

`check_terrain` is the ground of the Block 0 checks (research 0036): one kind per call, so a failure
names its shape. `house_terrain` is the training ground: the fixed house shapes of
docs/scorbi-terrain-catalog.csv (website repo) and Isaac Lab's own rough ground, slopes and steps,
each on ten levels. The pieces written for Scorbi are in terrain_impl.py, named by the lazy strings
below: Isaac Lab imports config modules before the simulation exists.
"""

import isaaclab.terrains as terrain_gen
from isaaclab.terrains import TerrainGeneratorCfg
from isaaclab.terrains.height_field.hf_terrains_cfg import HfRandomUniformTerrainCfg, HfTerrainBaseCfg
from isaaclab.utils import configclass

VERTICAL_SCALE = 0.001
"""Heights are stored in whole millimetres."""

CHECK_BORDER = 4.0
"""Flat ground around the checks' tiles [m]: a robot walks 3.6 m in a 20 s check, and one that walks off the edge of the world counts as a fall (research 0037)."""

KINDS = ("rough", "bumps", "slope", "wave", "mix", "pit", "house", "plain")


@configclass
class KeptTerrainGeneratorCfg(TerrainGeneratorCfg):
    """A generator that stays reachable after the scene is built, so the ground's heights can be looked up (ground.py)."""

    class_type: type | str = "{DIR}.terrain_impl:KeptTerrainGenerator"


@configclass
class HouseRoughCfg(HfRandomUniformTerrainCfg):
    """Random rough ground whose height grows with the level (Isaac Lab's own ignores the level)."""

    function: str = "{DIR}.terrain_impl:rough"
    top_range: tuple[float, float] = (0.003, 0.02)
    """Largest height at the first and at the last level [m]."""
    noise_range: tuple[float, float] = (0.0, 0.003)
    noise_step: float = 0.001
    downsampled_scale: float = 0.05


@configclass
class HouseRidgesCfg(HfTerrainBaseCfg):
    """Straight ridges across the tile both ways: door thresholds, a baby-gate bar, sliding-door tracks, cables.

    With `sign` -1 they are grooves: tile grout, floor vent slots, the gaps between deck boards.
    """

    function: str = "{DIR}.terrain_impl:ridges"
    height_range: tuple[float, float] = (0.005, 0.025)
    """Tallest ridge at the first and at the last level [m]. A ridge is between half of it and all of it."""
    width_cells: tuple[int, int] = (1, 3)
    spacing_range: tuple[float, float] = (0.2, 0.5)
    """Distance from one ridge to the next [m]."""
    double: float = 0.25
    """Share of ridges that get a second one two to four cells on: a door track."""
    sign: float = 1.0
    platform_width: float = 0.7


@configclass
class HouseRugsCfg(HfTerrainBaseCfg):
    """Raised flat patches with square edges: rugs, mats, a carpet-to-floor step. Half of them have a curled corner."""

    function: str = "{DIR}.terrain_impl:rugs"
    height_range: tuple[float, float] = (0.005, 0.025)
    size_range: tuple[float, float] = (0.3, 0.9)
    count: int = 6
    curl_range: tuple[float, float] = (0.01, 0.04)
    """How high a curled corner's tip is above the floor at the first and at the last level [m]. Was above the rug (65 mm at most) until research 0037."""
    curl_reach: float = 0.1
    platform_width: float = 0.7


@configclass
class HouseClutterCfg(HfTerrainBaseCfg):
    """Small flat-topped blocks: toy bricks, books, a power strip, socks. All low enough to step on or over."""

    function: str = "{DIR}.terrain_impl:clutter"
    height_range: tuple[float, float] = (0.008, 0.04)
    width_range: tuple[float, float] = (0.03, 0.15)
    count_range: tuple[int, int] = (20, 60)
    platform_width: float = 0.7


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


HOUSE_MIX = {"ridges": 0.15, "rugs": 0.10, "clutter": 0.15, "grooves": 0.05, "rough": 0.10, "waves": 0.05, "slope": 0.075, "slope_inv": 0.075, "steps": 0.05, "steps_inv": 0.05, "flat": 0.15}
"""Share of the columns each piece gets. House shapes 45%, rough ground and waves 15%, slopes 15%, steps 10%, flat 15%."""


def _house_pieces(cell: float) -> dict:
    hf = dict(horizontal_scale=cell, vertical_scale=VERTICAL_SCALE, border_width=0.0)
    return {
        "ridges": HouseRidgesCfg(**hf),
        "rugs": HouseRugsCfg(**hf),
        "clutter": HouseClutterCfg(**hf),
        "grooves": HouseRidgesCfg(sign=-1.0, height_range=(0.002, 0.010), width_cells=(1, 2), spacing_range=(0.1, 0.3), double=0.0, **hf),
        "rough": HouseRoughCfg(**hf),
        "waves": terrain_gen.HfWaveTerrainCfg(amplitude_range=(0.003, 0.015), num_waves=4, **hf),
        # ramps up to 25 degrees, down from a platform and up from one
        "slope": terrain_gen.HfPyramidSlopedTerrainCfg(slope_range=(0.0, 0.47), platform_width=0.7, **hf),
        "slope_inv": terrain_gen.HfInvertedPyramidSlopedTerrainCfg(slope_range=(0.0, 0.47), platform_width=0.7, **hf),
        # steps of 5 to 40 mm, 0.24 m deep
        "steps": terrain_gen.HfPyramidStairsTerrainCfg(step_height_range=(0.005, 0.04), step_width=0.24, platform_width=0.7, **hf),
        "steps_inv": terrain_gen.HfInvertedPyramidStairsTerrainCfg(step_height_range=(0.005, 0.04), step_width=0.24, platform_width=0.7, **hf),
        # hardwood, laminate, vinyl, linoleum, concrete: their difference is grip, which each foot draws for itself
        "flat": terrain_gen.MeshPlaneTerrainCfg(),
    }


def _generator(chosen: dict, cell: float, tile: float, rows: int, cols: int, heightfield: bool, curriculum: bool, border: float) -> TerrainGeneratorCfg:
    for piece in chosen.values():
        piece.convert_to_heightfield = heightfield
    return KeptTerrainGeneratorCfg(
        size=(tile, tile),
        border_width=border,
        num_rows=rows,
        num_cols=cols,
        horizontal_scale=cell,
        vertical_scale=VERTICAL_SCALE,
        slope_threshold=0.75,
        use_cache=False,
        seed=0,
        curriculum=curriculum,
        sub_terrains=chosen,
    )


def house_terrain(cell: float = 0.015, tile: float = 2.1, rows: int = 10, cols: int = 20, curriculum: bool = True, border: float = 2.0) -> TerrainGeneratorCfg:
    """The training ground: `rows` levels of each piece of HOUSE_MIX, on `cols` columns."""
    assert abs(tile / cell - round(tile / cell)) < 1e-6, f"a {tile} m tile is not a whole number of {cell} m cells: the tiles would not meet"
    chosen = _house_pieces(cell)
    for name, piece in chosen.items():
        piece.proportion = HOUSE_MIX[name]
    return _generator(chosen, cell, tile, rows, cols, True, curriculum, border)


def pit_terrain(cell: float = 0.015, tile: float = 2.1, rows: int = 10, cols: int = 20, border: float = 2.0) -> TerrainGeneratorCfg:
    """Steps only, for a walk that has to climb out of a pit (research 0104): four columns in five are the house ground's pits
    (`steps_inv`, a robot starts at the bottom), one in five its pyramids. The same ten levels, 5 to 40 mm a step."""
    pieces = _house_pieces(cell)
    chosen = {"steps_inv": pieces["steps_inv"], "steps": pieces["steps"]}
    chosen["steps_inv"].proportion, chosen["steps"].proportion = 0.8, 0.2
    return _generator(chosen, cell, tile, rows, cols, True, True, border)


def check_terrain(kind: str, cell: float, tile: float, rows: int, cols: int, heightfield: bool = True) -> TerrainGeneratorCfg:
    """One kind of ground on `rows` x `cols` tiles of `tile` m, on a grid of `cell` m: every level at random, the house ground in rows of rising level.

    `heightfield` False keeps the ground a triangle mesh in the simulator; True lets Newton turn it
    into a height field.
    """
    assert kind in KINDS, kind
    if kind == "house":
        return house_terrain(cell, tile, rows, cols, border=CHECK_BORDER)
    pieces = _pieces(cell)
    if kind == "pit":
        # a 20 mm pit with a 0.6 m floor: the robot starts on the pit's floor. If the simulator collided
        # with the ground's convex hull, the floor would be 20 mm higher than the mesh says.
        chosen = {"pit": terrain_gen.MeshPitTerrainCfg(pit_depth_range=(0.02, 0.02), platform_width=0.6)}
    elif kind == "plain":
        # flat tiles and nothing else: a plane, but collided with as the terrain is
        chosen = {"flat": terrain_gen.MeshPlaneTerrainCfg()}
    elif kind == "mix":
        chosen = pieces
    else:
        chosen = {kind: pieces[kind]}
    for piece in chosen.values():
        piece.proportion = 1.0 / len(chosen)
    return _generator(chosen, cell, tile, rows, cols, heightfield, False, CHECK_BORDER)
