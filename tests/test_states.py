from game.states import GameState

def test_initial_state():
    state = GameState()
    assert state.positions == (0, 0, 0, 0)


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