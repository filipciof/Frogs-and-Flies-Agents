import numpy as np
import math
from .game import WIDTH, HEIGHT


def encode_tabular(state, player_id):
    frog = state["frogs"][player_id]

    jump_phase = (
        1 + min(3, int(frog["jump_t"] * 4))
        if frog["is_jumping"] else 0
    )

    tongue_phase = (
        1 + min(2, int(frog["tongue_t"] * 3))
        if frog["is_tongue_out"] else 0
    )

    if not state["flies"]:
        return (
            frog["side"],
            jump_phase,
            tongue_phase,
            None,
            None,
            None
        )

    fly = min(
        state["flies"],
        key=lambda fly: (
            (fly["x"] - frog["x"]) ** 2 +
            (fly["y"] - frog["y"]) ** 2
        )
    )

    bin_size = 25

    dx = round((fly["x"] - frog["x"]) / bin_size)
    dy = round((fly["y"] - frog["y"]) / bin_size)

    direction = 1 if fly["vx"] > 0 else -1

    return (
        frog["side"],
        jump_phase,
        tongue_phase,
        dx,
        dy,
        direction
    )


def encode_network(state, player_id):
    frog = state["frogs"][player_id]

    features = [
        frog["x"] / WIDTH,
        frog["y"] / HEIGHT,
        frog["side"],
        frog["is_jumping"],
        frog["jump_t"],
        frog["is_tongue_out"],
        frog["tongue_t"],
    ]

    flies = sorted(
        state["flies"],
        key=lambda fly: (
            (fly["x"] - frog["x"]) ** 2 +
            (fly["y"] - frog["y"]) ** 2
        )
    )[:3]

    for fly in flies:
        features.extend([
            (fly["x"] - frog["x"]) / WIDTH,
            (fly["y"] - frog["y"]) / HEIGHT,
            fly["vx"] / WIDTH,
            1,  # Fly exists
        ])

    for _ in range(3 - len(flies)):
        features.extend([0, 0, 0, 0])

    return np.array(features, dtype=np.float32)

N_TILINGS = 8
TILES_PER_TILING = 8192
TILE_FEATURE_SIZE = N_TILINGS * TILES_PER_TILING


def encode_tiles(state, player_id):
    frog = state["frogs"][player_id]

    fly = min(
        state["flies"],
        key=lambda f: (
            (f["x"] - frog["x"]) ** 2
            + (f["y"] - frog["y"]) ** 2
        ),
        default=None
    )

    tiles = []

    for i in range(N_TILINGS):
        offset = i / N_TILINGS

        jump_bin = (
            math.floor(frog["jump_t"] / 0.25 + offset)
            if frog["is_jumping"] else -1
        )

        tongue_bin = (
            math.floor(frog["tongue_t"] / 0.1 + offset)
            if frog["is_tongue_out"] else -1
        )

        if fly is not None:
            dx = fly["x"] - frog["x"]
            dy = fly["y"] - frog["y"]

            dx_bin = math.floor(dx / 25 + offset)
            dy_bin = math.floor(dy / 25 + (3 * offset) % 1)

            direction = 1 if fly["vx"] > 0 else -1
        else:
            dx_bin = dy_bin = direction = 0

        tile = (
            player_id,
            frog["side"],
            jump_bin,
            tongue_bin,
            dx_bin,
            dy_bin,
            direction
        )

        index = (
            i * TILES_PER_TILING
            + hash(tile) % TILES_PER_TILING
        )

        tiles.append(index)

    return np.array(tiles, dtype=np.int64)