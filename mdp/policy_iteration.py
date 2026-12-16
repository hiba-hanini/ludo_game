from mdp.utils import initialize_policy, Q_fct, norme_infinie, initialize_V, extract_policy, bellman_backward
from game.config import DICE_FACES



def policy_evaluation(states, policy, V, epsilon, max_iter=10000):
    for _ in range(max_iter):
        new_V = initialize_V(states)
        for state in states :
            if state.is_final_state():
                continue
            new_v = sum(Q_fct(state, policy[state][dice_roll], dice_roll, V) for dice_roll in range(1, DICE_FACES+1)) / DICE_FACES
            new_V[state] = new_v
        V = new_V
        if norme_infinie(new_V, V) < epsilon:
            break
    return V
            
    

def policy_iteration(states, epsilon=1e-6, max_iterations=10000):
    # values = {state: 0.0 for state in states}
    policy = initialize_policy(states)
    V = initialize_V(states)
    for iteration in range(1, max_iterations + 1):
        new_V = policy_evaluation(states, policy, V, epsilon)
        delta = norme_infinie(V, new_V)
        V = new_V
        # policy_new = extract_policy(states, V)
        # if policy_new == policy:
        #     break
        if delta < epsilon :
            break
        policy = extract_policy(states, V)

    return V, policy, iteration
