from game.actions import choose_token_to_move, get_legal_actions
from game.states import GameState
from game.config import NUMBER_OF_TOKENS, FINAL_POSITION
import random

def test_choose_token_to_move(monkeypatch):
    # Mock input to simulate user input
    random.seed(0)
    state = GameState()
    monkeypatch.setattr('builtins.input', lambda _: '1')
    token = choose_token_to_move(state, 6)
    assert token == 1

    positions = [1] * NUMBER_OF_TOKENS
    state_moved = GameState(positions=positions)
    monkeypatch.setattr('builtins.input', lambda _: '2')
    token = choose_token_to_move(state_moved, 3)
    assert token == 2

    inputs = iter(["5", "1"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    token = choose_token_to_move(state_moved, 4)
    assert token == 1

    # First choice is illegal, second choice is legal
    inputs = iter(["1", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    results = iter([False, True])
    monkeypatch.setattr(
        "game.actions.is_legal_move_token",
        lambda token, dice: next(results)
    )
    token = choose_token_to_move(state_moved, 3)
    assert token == 2


def test_get_legal_actions():
    positions = [0] + [random.randint(1, FINAL_POSITION - 1) for _ in range(NUMBER_OF_TOKENS - 1)] # first token is at position 0, others randomly placed
    state = GameState(positions=positions)
    legal_actions = get_legal_actions(state, 1) # all tokens can move except the first one
    assert legal_actions == [i+1 for i in range(NUMBER_OF_TOKENS) if positions[i] != 0]

    positions = tuple(0 for _ in range(NUMBER_OF_TOKENS))
    state = GameState(positions=positions)
    legal_actions = get_legal_actions(state, 6)
    assert legal_actions ==  [i+1 for i in range(NUMBER_OF_TOKENS)]

    positions = tuple(FINAL_POSITION-1 for _ in range(NUMBER_OF_TOKENS) )
    state = GameState(positions=positions)
    legal_actions = get_legal_actions(state, 4)
    assert legal_actions == []


