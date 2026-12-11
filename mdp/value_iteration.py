from game.actions import get_legal_actions
from game.config import DICE_FACES
from mdp.bellman import bellman_backward
from mdp.transitions import transition


"""
Value Iteration for MDP :

1. Initialize the value function for all states to zero.

2. Repeat until convergence:

    a. For each state :

        i. for each action available in that state:
            - Calculate the expected value of taking that action :
            = V(s) = R(s) + E[V(s')]
            where s' is the next state after taking an action from state s
        
        ii. Update the value of the state to be the maximum expected value over all actions.

3. The value function will converge to the optimal value function, and the policy can be derived from it by choosing the action that maximizes the expected value for each state.
"""


def extract_policy(states, values):
    """Extract optimal policy"""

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


def value_iteration(states, epsilon=1e-6, max_iterations=10000):
    """Run Value Iteration on the Ludo MDP using bellman_backward."""
    values = {state: 0.0 for state in states}

    for iteration in range(1, max_iterations + 1):
        delta = 0.0
        new_values = {}

        for state in states:
            new_v = bellman_backward(state, values)
            new_values[state] = new_v
            delta = max(delta, abs(values[state] - new_v))

        values = new_values
        if delta < epsilon:
            break

    policy = extract_policy(states, values)
    return values, policy, iteration
