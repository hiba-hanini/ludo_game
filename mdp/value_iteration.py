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


def value_iteration(states, actions, transition_function, reward_function, discount_factor=1.0, epsilon=1e-6):
    """
    states : list of all possible states in the MDP
    actions : dict mapping each state to a list of available actions in that state
    transition_function : function that takes a state and an action and returns a dict mapping next states to their probabilities
    reward_function : function that takes a state and an action and returns the immediate
    reward : reward for taking that action in that state
    discount_factor : discount factor for future rewards (default is 1.0)
    epsilon : threshold for convergence (default is 1e-6)
    """
    values = {state: 0 for state in states}
    
    while True:
        delta = 0

        for state in states:
            v = values[state]
            max_value = float('-inf')
        
            for action in actions[state]:
                expected_value = sum(transition_function(state, action, next_state) * values[next_state] for next_state in states)
                value = reward_function(state, action) + discount_factor * expected_value
                max_value = max(max_value, value)

            values[state] = max_value # type: ignore
            delta = max(delta, abs(v - values[state]))

        if delta < epsilon:
            policy = {state: max(actions[state], key=lambda action: sum(transition_function(state, action, next_state) * values[next_state] for next_state in states)) for state in states}
            break

    return values, policy