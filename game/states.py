from game.rules import is_legal_move_token
from game.config import INITIAL_POSITION, FINAL_POSITION, NUMBER_OF_TOKENS
from itertools import product

class GameState:
    def __init__(self, positions=None):
        if positions is None:
            self.positions = tuple(INITIAL_POSITION for _ in range(NUMBER_OF_TOKENS))
        else:
            assert len(positions) == NUMBER_OF_TOKENS, f"Expected {NUMBER_OF_TOKENS} positions, got {len(positions)}"
            assert all(isinstance(pos, int) for pos in positions), "All positions must be integers."
            assert all(INITIAL_POSITION <= pos <= FINAL_POSITION for pos in positions), f"All positions must be between {INITIAL_POSITION} and {FINAL_POSITION}."
            self.positions = tuple(positions)


    def __eq__(self, other):
        return isinstance(other, GameState) and self.positions == other.positions

    def __hash__(self):
        return hash(self.positions)

    def __repr__(self):
        text = "GameState :"
        for i in range(NUMBER_OF_TOKENS):
            text += f" Token {i + 1}: {self.positions[i]}"
        return text

    def get_all_states(self):
        all_states = [GameState(positions=pos) for pos in product(range(INITIAL_POSITION, FINAL_POSITION + 1), repeat=NUMBER_OF_TOKENS)]
        return all_states

    def move_token(self, token_chosen, result_dice):
        token_index = token_chosen - 1

        if not is_legal_move_token(self.positions[token_index], result_dice):
            raise ValueError(f"Token {token_chosen} cannot be moved with dice roll {result_dice}.")
        
        if is_legal_move_token(self.positions[token_index], result_dice):
            if self.positions[token_index] == INITIAL_POSITION:
                new_position = 1
            else:
                new_position = self.positions[token_index] + result_dice
            return GameState(positions=self.positions[:token_index] + (new_position,) + self.positions[token_index + 1:])

    def is_final_state(self):
        return all(pos == FINAL_POSITION for pos in self.positions)

    def get_state(self):
        return self.positions

    def get_all_possible_states(self, dice_roll):
        possible_states = []
        for token in range(1, NUMBER_OF_TOKENS + 1):
            if is_legal_move_token(self.positions[token - 1], dice_roll):
                new_state = self.move_token(token, dice_roll)
                possible_states.append(new_state)
        return possible_states