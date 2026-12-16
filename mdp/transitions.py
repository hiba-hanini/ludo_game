def transition(state, action, dice_roll):
    if action is None:
        return state
    return state.move_token(action, dice_roll)