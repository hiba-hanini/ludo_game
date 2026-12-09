from game.rules import is_legal_move_token
from game.config import NUMBER_OF_TOKENS


def choose_token_to_move(state, dice_roll):
    token_to_move = int(input(
        f"Choose a token to move (1-{NUMBER_OF_TOKENS}) "
        f"for dice roll {dice_roll}: "
    ))

    if token_to_move < 1 or token_to_move > NUMBER_OF_TOKENS:
        print("Invalid token choice.")
        return choose_token_to_move(state, dice_roll)

    position = state.positions[token_to_move - 1]

    if not is_legal_move_token(position, dice_roll):
        print("This token cannot move. Choose another one.")
        return choose_token_to_move(state, dice_roll)

    return token_to_move


def get_legal_actions(state, dice_roll):
    legal_actions = []

    for token in range(1, NUMBER_OF_TOKENS + 1):
        position = state.positions[token - 1]

        if is_legal_move_token(position, dice_roll):
            legal_actions.append(token)

    return legal_actions