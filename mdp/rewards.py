from game.config import FINAL_POSITION, INITIAL_POSITION

def reward_function(state):
    """count the number of rounds to reach the final state"""
    if state.is_final_state():
        return 0  # Reward for reaching the final state
    
    return 1 