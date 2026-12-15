from mdp.utils import L_operator, norme_infinie, extract_policy


def value_iteration(states, epsilon=1e-6, max_iterations=10000):
    """Run Value Iteration on the Ludo MDP using bellman_backward."""
    V = {state: 0.0 for state in states} # initialize value function 

    for iteration in range(1, max_iterations + 1):
        delta = 0.0
        new_v = L_operator(V)
        delta = norme_infinie(V, new_v)
        if delta < epsilon:
            break
        V = new_v

    policy = extract_policy(states, V)
    return V, policy, iteration
