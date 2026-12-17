
from itertools import combinations_with_replacement
from game.config import DICE_FACES as DICE

def solve(num_tokens, final_pos):
    states = sorted(
        combinations_with_replacement(range(final_pos + 1), num_tokens),
        key=sum,
        reverse=True,
    )
    V = {}
    policy = {} 
    # policy[state][dice] -> token position instead of idx token

    for state in states:
        if state[0] == final_pos: # since it's sorted, this means all tokens are home
            V[state] = 0.0
            policy[state] = {d: None for d in range(1, DICE + 1)}
            continue

        policy[state] = {}
        total = 0.0
        k = 0

        for dice_roll in range(1, DICE + 1):

            best, best_position = None, None
            
            for token_idx, token_position in enumerate(state):
                if token_idx > 0 and state[token_idx] == state[token_idx - 1]:
                    # move the first or the second => same canon state
                    continue

                if token_position == final_pos:
                    continue

                if token_position == 0:
                    if dice_roll != 6:
                        continue
                    next_position = 1
                else:
                    next_position = token_position + dice_roll
                    if next_position > final_pos:
                        continue
 
                next_state = tuple(sorted(state[:token_idx] + (next_position,) + state[token_idx + 1:]))
                
                v = V[next_state]

                if best is None or v < best:
                    # minimum of actions
                    best, best_position = v, token_position

            policy[state][dice_roll] = best_position
            
            if best is None:
                k += 1
            else:
                total += best

        # Direct bellman equation 
        # V(s) = 1 + 1/DICE * (total + k V(s))
        # <=> V(s) = (DICE + total) / (DICE - k)

        V[state] = (DICE + total) / (DICE - k)
    return V, policy