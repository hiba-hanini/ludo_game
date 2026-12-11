from game.actions import choose_token_to_move, get_legal_actions
from game.states import GameState
import random

def test_choose_token_to_move(monkeypatch):
    # Mock input to simulate user input
    random.seed(0)
    state = GameState()
    monkeypatch.setattr('builtins.input', lambda _: '1')
    token = choose_token_to_move(state, 6)
    assert token == 1

    state_moved = GameState(positions=(1, 1, 0, 0))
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
    state = GameState(positions=(0, 1, 2, 3))
    legal_actions = get_legal_actions(state, 1)
    assert legal_actions == [2, 3, 4]

    state = GameState(positions=(0, 0, 0, 0))
    legal_actions = get_legal_actions(state, 6)
    assert legal_actions == [1, 2, 3, 4]

    state = GameState(positions=(57, 57, 57, 56))
    legal_actions = get_legal_actions(state, 4)
    assert legal_actions == []