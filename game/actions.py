from game.rules import is_legal_move_token
from game.config import NUMBER_OF_TOKENS

def choose_token_to_move(dice_roll):
    token_to_move = int(input(f"Choose a token to move (1-{NUMBER_OF_TOKENS}) for dice roll {dice_roll}: "))
    if token_to_move < 1 or token_to_move > NUMBER_OF_TOKENS:
        print(f"Invalid token choice. Please choose a number between 1 and {NUMBER_OF_TOKENS}.")
        return choose_token_to_move(dice_roll)
    if not is_legal_move_token(token_to_move, dice_roll):
        print(f"Token {token_to_move} cannot be moved with dice roll {dice_roll}. Please choose another token.")
        return choose_token_to_move(dice_roll)
    return token_to_move