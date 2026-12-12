import numpy as np
from .game import WIDTH, HEIGHT

# Actions
WAIT = 0
JUMP = 1
TONGUE = 2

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

def get_legal_actions_tabular(state):
    _, jump_phase, tongue_phase, *_ = state

    actions = [WAIT]

    if jump_phase == 0:
        actions.append(JUMP)

    if tongue_phase == 0:
        actions.append(TONGUE)

    return actions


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

def get_legal_actions_network(state):
    actions = [WAIT]

    is_jumping = state[3]
    is_tongue_out = state[5]

    if not is_jumping:
        actions.append(JUMP)

    if not is_tongue_out:
        actions.append(TONGUE)

    return actions