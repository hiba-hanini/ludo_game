
from game.states import INITIAL_POSITION, FINAL_POSITION

def is_legal_move_token(position, dice):    
    if position == FINAL_POSITION:
        return False
    if position == INITIAL_POSITION:
        return dice == 6
    return position + dice <= FINAL_POSITION
