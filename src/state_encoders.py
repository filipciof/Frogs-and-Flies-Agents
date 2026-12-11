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