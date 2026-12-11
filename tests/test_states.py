from game.states import GameState
from game.config import INITIAL_POSITION, FINAL_POSITION, NUMBER_OF_TOKENS

def test_initial_state():
    state = GameState()
    assert state.positions == (INITIAL_POSITION,) * NUMBER_OF_TOKENS

def test_wrong_initialization():
    try:
        GameState(positions=(INITIAL_POSITION,) * (NUMBER_OF_TOKENS - 1))
    except AssertionError as e:
        assert str(e) == f"Expected {NUMBER_OF_TOKENS} positions, got {NUMBER_OF_TOKENS - 1}"

    try:
        GameState(positions=(INITIAL_POSITION, INITIAL_POSITION, INITIAL_POSITION, "a"))
    except AssertionError as e:
        assert str(e) == "All positions must be integers."

    try:
        GameState(positions=(INITIAL_POSITION, INITIAL_POSITION, INITIAL_POSITION, FINAL_POSITION + 1))
    except AssertionError as e:
        assert str(e) == f"All positions must be between {INITIAL_POSITION} and {FINAL_POSITION}."

def test_equality():
    state1 = GameState(positions=(1, 2, 3, 4))
    state2 = GameState(positions=(1, 2, 3, 4))
    state3 = GameState(positions=(4, 3, 2, 1))

    assert state1 == state2
    assert state1 != state3


def test_state_hashing():
    s1 = GameState((5, 10, 15, 0))
    s2 = GameState((5, 10, 15, 0))

    states = {s1, s2}

    assert len(states) == 1

def test_state_repr():
    state = GameState(positions=(1, 2, 3, 4))
    expected_repr = "GameState : Token 1: 1 Token 2: 2 Token 3: 3 Token 4: 4"
    assert repr(state) == expected_repr


def test_get_state():
    state = GameState(positions=(1, 2, 3, 4))
    assert state.get_state() == (1, 2, 3, 4)

def test_get_all_possible_states():
    state = GameState(positions=(0, 1, 2, 3))
    possible_states = state.get_all_possible_states(1)

    expected_states = [
        GameState(positions=(0, 2, 2, 3)),
        GameState(positions=(0, 1, 3, 3)),
        GameState(positions=(0, 1, 2, 4)),
    ]

    assert all(state in possible_states for state in expected_states)

def test_move_token():
    state = GameState(positions=(5, 0, 0, 0))
    new_state = state.move_token(1, 3)

    assert new_state.positions == (8, 0, 0, 0)


def test_exit_base():
    state = GameState()
    new_state = state.move_token(1, 6)

    assert new_state.positions == (1, 0, 0, 0)


def test_final_state():
    state = GameState(positions=(57, 57, 57, 57))
    assert state.is_final_state() is True


def test_non_final_state():
    state = GameState(positions=(57, 57, 57, 0))
    assert state.is_final_state() is False

def test_illegal_move():
    state = GameState(positions=(57, 57, 57, 0))
    try:
        state.move_token(4, 3)
    except ValueError as e:
        assert str(e) == "Token 4 cannot be moved with dice roll 3."