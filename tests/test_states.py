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
        GameState(positions=(INITIAL_POSITION,) * (NUMBER_OF_TOKENS - 1) + ("a",))
    except AssertionError as e:
        assert str(e) == "All positions must be integers."

    try:
        GameState(positions=(INITIAL_POSITION,) * (NUMBER_OF_TOKENS - 1) + (FINAL_POSITION + 1,))
    except AssertionError as e:
        assert str(e) == f"All positions must be between {INITIAL_POSITION} and {FINAL_POSITION}."

def test_equality():
    positions = tuple(range(1, NUMBER_OF_TOKENS + 1))
    state1 = GameState(positions=positions)
    state2 = GameState(positions=positions)
    state3 = GameState(positions=positions[::-1])

    assert state1 == state2
    assert state1 != state3



def test_state_hashing():
    positions = tuple(range(1, NUMBER_OF_TOKENS + 1))
    s1 = GameState(positions=positions)
    s2 = GameState(positions=positions)

    assert len({s1, s2}) == 1

def test_state_repr():
    positions = tuple(range(1, NUMBER_OF_TOKENS + 1))
    state = GameState(positions=positions)
    expected = "GameState :" + "".join(
        f" Token {i + 1}: {pos}" for i, pos in enumerate(positions)
    )
    assert repr(state) == expected

def test_get_state():
    positions = tuple(range(1, NUMBER_OF_TOKENS + 1))
    assert GameState(positions=positions).get_state() == positions


def test_get_all_possible_states():
    state = GameState(positions=(1,) * NUMBER_OF_TOKENS)
    possible_states = state.get_all_possible_states(1)

    expected_states = []
    for i in range(NUMBER_OF_TOKENS):
        positions = [1] * NUMBER_OF_TOKENS
        positions[i] = 2
        expected_states.append(GameState(positions=tuple(positions)))

    assert len(possible_states) == NUMBER_OF_TOKENS
    assert set(possible_states) == set(expected_states)


def test_move_token():
    state = GameState(positions=(5,) * NUMBER_OF_TOKENS)
    new_state = state.move_token(1, 3)

    assert new_state.positions[0] == 8
    assert new_state.positions[1:] == state.positions[1:]


def test_move_token_does_not_mutate_original():
    state = GameState(positions=(5,) * NUMBER_OF_TOKENS)
    state.move_token(1, 3)

    assert state.positions[0] == 5


def test_exit_base():
    state = GameState()
    new_state = state.move_token(1, 6)

    assert new_state.positions[0] == 1
    assert new_state.positions[1:] == (INITIAL_POSITION,) * (NUMBER_OF_TOKENS - 1)


def test_final_state():
    state = GameState(positions=(FINAL_POSITION,) * NUMBER_OF_TOKENS)
    assert state.is_final_state() is True


def test_non_final_state():
    positions = (FINAL_POSITION,) * (NUMBER_OF_TOKENS - 1) + (INITIAL_POSITION,)
    state = GameState(positions=positions)
    assert state.is_final_state() is False


def test_illegal_move():
    state = GameState(positions=(FINAL_POSITION,) * NUMBER_OF_TOKENS)
    try:
        state.move_token(1, 3)
    except ValueError as e:
        assert str(e) == "Token 1 cannot be moved with dice roll 3."


def test_get_all_states():
    state = GameState()
    all_states = state.get_all_states()

    expected_number_of_states = (FINAL_POSITION - INITIAL_POSITION + 1) ** NUMBER_OF_TOKENS
    assert len(all_states) == expected_number_of_states

    # Check that all states are unique
    assert len(set(all_states)) == expected_number_of_states