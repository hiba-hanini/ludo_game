from game.actions import get_legal_actions
from mdp.transitions import transition
from mdp.rewards import reward_function
from game.config import DICE_FACES

"""
    Bellman equation with backward induction
    V(s) = R(s) + E[V(s')]
    where s' is the next state after taking an action from state s
"""

def bellman_backward(state, values):
    if state.is_final_state():
        return 0 

    expected_future_cost = 0

    for dice_roll in range(1, DICE_FACES + 1):
        legal_actions = get_legal_actions(state, dice_roll)

        if not legal_actions:
            best_future_cost = values[state]
        else:
            future_costs = []
            best_future_value = min(
                values[transition(state, action, dice_roll)]
                for action in legal_actions
            )

        expected_future_cost += best_future_value / DICE_FACES

    return reward_function(state) + expected_future_cost