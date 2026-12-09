
from game.config import FINAL_POSITION, INITIAL_POSITION

def is_legal_move_token(position, dice):    
    if position == FINAL_POSITION:
        return False
    if position == INITIAL_POSITION:
        return dice == 6
    return position + dice <= FINAL_POSITION
