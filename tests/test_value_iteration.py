import pytest

import mdp.bellman as bellman
from mdp.value_iteration import value_iteration, extract_policy
from game.config import DICE_FACES, FINAL_POSITION, NUMBER_OF_TOKENS
from game.states import GameState
import mdp.utils as utils


class FakeState:
    """État minimal, hashable par identité."""
    def __init__(self, name, final=False):
        self.name = name
        self.final = final

    def is_final_state(self):
        return self.final

    def __repr__(self):
        return f"FakeState({self.name})"


@pytest.fixture
def patch_mdp(monkeypatch):
    def _patch(legal):
        for module in (bellman, utils):
            monkeypatch.setattr(module, "get_legal_actions", legal)
            monkeypatch.setattr(module, "transition", lambda s, a, d: a)
        monkeypatch.setattr(bellman, "reward_function", lambda s: 1)
    return _patch


def test_deterministic_chain(patch_mdp):
    a, b, f = FakeState("a"), FakeState("b"), FakeState("f", final=True)
    nxt = {a: b, b: f}
    patch_mdp(legal=lambda s, d: [nxt[s]])

    values, policy, iterations = value_iteration([a, b, f])

    assert values[f] == 0
    assert values[b] == pytest.approx(1)
    assert values[a] == pytest.approx(2)
    assert iterations == 3  # a=1,b=1 puis a=2 puis delta=0


def test_stochastic_self_loop(patch_mdp):
    s, f = FakeState("s"), FakeState("f", final=True)
    patch_mdp(legal=lambda state, d: [f] if d <= 3 else [])

    values, _, _ = value_iteration([s, f])

    assert values[s] == pytest.approx(2, abs=1e-4)


def test_stops_at_max_iterations(patch_mdp):
    s = FakeState("s")
    patch_mdp(legal=lambda state, d: [])

    values, _, iterations = value_iteration([s], max_iterations=5)

    assert iterations == 5
    assert values[s] == pytest.approx(5)


def test_policy_picks_lowest_value(patch_mdp):
    s = FakeState("s")
    good = FakeState("good", final=True)
    bad = FakeState("bad")
    patch_mdp(legal=lambda state, d: {s: [bad, good], bad: [good]}[state])

    values, policy, _ = value_iteration([s, good, bad])

    assert values[s] == pytest.approx(1)
    assert all(policy[s][d] is good for d in range(1, DICE_FACES + 1))


def test_policy_for_final_and_blocked_states(patch_mdp):
    s, f = FakeState("s"), FakeState("f", final=True)
    patch_mdp(legal=lambda state, d: [])

    policy = extract_policy([s, f], {s: 0.0, f: 0.0})

    assert policy[f] == {d: None for d in range(1, DICE_FACES + 1)}
    assert policy[s] == {d: None for d in range(1, DICE_FACES + 1)}
