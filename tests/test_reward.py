from mdp.rewards import reward_function


class MockState:
    def __init__(self, final_state):
        self.final_state = final_state

    def is_final_state(self):
        return self.final_state
        

def test_reward_function():
    final_state = MockState(final_state=True)
    assert reward_function(final_state) == 0

    non_final_state = MockState(final_state=False)
    assert reward_function(non_final_state) == 1