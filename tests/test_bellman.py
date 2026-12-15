
import pytest

import mdp.bellman as bellman

class FakeState:
    def __init__(self, name, final=False):
        self.name = name
        self.final = final

    def is_final_state(self):
        return self.final

    def __repr__(self):
        return self.name


@pytest.fixture
def state():
    return FakeState("S0")


def test_bellman_final_state(state):
    """A final state must have a value of zero."""

    state.final = True

    assert bellman.bellman_backward(state, {}) == 0


def test_bellman_no_legal_actions(state, monkeypatch):
    """If no action is legal, the player stays in the same state."""

    values = {state: 10}

    monkeypatch.setattr(
        bellman, "get_legal_actions",
        lambda state, dice: []
    )

    monkeypatch.setattr(
        bellman, "reward_function",
        lambda state: 1
    )

    result = bellman.bellman_backward(state, values)

    assert result == pytest.approx(11)


def test_bellman_single_legal_action(state, monkeypatch):
    """The function must use the value of the resulting state."""

    next_state = FakeState("S1")
    values = {state: 10, next_state: 5}

    monkeypatch.setattr(
        bellman, "get_legal_actions",
        lambda state, dice: ["move"]
    )

    monkeypatch.setattr(
        bellman, "transition",
        lambda state, action, dice: next_state
    )

    monkeypatch.setattr(
        bellman, "reward_function",
        lambda state: 2
    )

    result = bellman.bellman_backward(state, values)

    assert result == pytest.approx(7)


def test_bellman_selects_minimum_future_cost(state, monkeypatch):
    """The function must select the action with the minimum future cost."""

    best_state = FakeState("S_best")
    worst_state = FakeState("S_worst")

    values = {
        state: 10,
        best_state: 3,
        worst_state: 8
    }

    monkeypatch.setattr(
        bellman, "get_legal_actions",
        lambda state, dice: ["action_1", "action_2"]
    )

    monkeypatch.setattr(
        bellman, "transition",
        lambda state, action, dice:
            best_state if action == "action_1" else worst_state
    )

    monkeypatch.setattr(
        bellman, "reward_function",
        lambda state: 0
    )

    result = bellman.bellman_backward(state, values)

    assert result == pytest.approx(3)


def test_bellman_expected_future_cost(state, monkeypatch):
    """The function must average the future costs over all dice faces."""

    next_states = {
        dice: FakeState(f"S{dice}")
        for dice in range(1, bellman.DICE_FACES + 1)
    }

    values = {
        next_states[dice]: dice * 2
        for dice in next_states
    }

    monkeypatch.setattr(
        bellman, "get_legal_actions",
        lambda state, dice: ["move"]
    )

    monkeypatch.setattr(
        bellman, "transition",
        lambda state, action, dice: next_states[dice]
    )

    monkeypatch.setattr(
        bellman, "reward_function",
        lambda state: 1
    )

    result = bellman.bellman_backward(state, values)

    expected = 1 + sum(
        dice * 2 for dice in range(1, bellman.DICE_FACES + 1)
    ) / bellman.DICE_FACES

    assert result == pytest.approx(expected)