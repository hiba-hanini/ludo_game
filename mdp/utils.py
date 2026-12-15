"""utils.py"""

from mdp.bellman import bellman_backward
from game.actions import get_legal_actions
from game.config import DICE_FACES
from mdp.rewards import reward_function
from mdp.transitions import transition

def Q_fct(state, action, dice_roll, V):
    return reward_function(state) + V[transition(state, action, dice_roll)]

def L_operator(V):
    """Apply the L operator to the value function V."""
    new_V = {}
    for state in V:
        new_V[state] = bellman_backward(state, V)
    return new_V


def norme_infinie(V1, V2):
    """Compute the L1 distance between two value functions V1 and V2."""
    return max(abs(V1[state] - V2[state]) for state in V1)


def extract_policy(states, values):
    """Extract optimal policy
    policy = {
        state: {
            dice_roll: action
        }
    }
    """
    policy = {}
    for state in states:
        if state.is_final_state():
            policy[state] = {d: None for d in range(1, DICE_FACES + 1)}
            continue

        state_policy = {}
        for dice_roll in range(1, DICE_FACES + 1):
            legal_actions = get_legal_actions(state, dice_roll)
            if not legal_actions:
                state_policy[dice_roll] = None
            else:
                state_policy[dice_roll] = min(
                    legal_actions,
                    key=lambda action: values[transition(state, action, dice_roll)],
                )
        policy[state] = state_policy
    return policy


def initialize_policy(states):
    """Initialize a random policy for all states.
    policy = {
        state: {
            dice_roll: action
        }
    }
    """
    policy = {}
    for state in states:
        policy[state] = {}
        for dice_roll in range(1, DICE_FACES + 1):
            actions = [] if state.is_final_state() else get_legal_actions(state, dice_roll)
            policy[state][dice_roll] = actions[0] if actions else None # we choose the first legal action as the initial policy
    return policy


def initialize_V(states):
    return {state : 0.0 for state in states}