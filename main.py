from game.actions import choose_token_to_move
from game.states import GameState

import random

def main():
    print("Welcome to the Ludo Game!")
    state = GameState()
    dice_roll = random.randint(1, 6)
    while dice_roll != 6:
        print(f"You rolled a {dice_roll}. You need to roll a 6 to start.")
        dice_roll = random.randint(1, 6)
    print(f"You rolled a {dice_roll}. You can start moving your tokens!")
    token_to_move = choose_token_to_move(dice_roll)
    state_new = state.move_token(token_to_move, dice_roll)
    print(f"Token {token_to_move} moved to position {state_new.positions}.")


if __name__ == "__main__":
    main()