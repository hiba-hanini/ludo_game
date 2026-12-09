
from game.rules import is_legal_move_token


def test_rules():
    assert not is_legal_move_token(0, 3)
    assert is_legal_move_token(0, 6)
    assert is_legal_move_token(20, 4)
    assert not is_legal_move_token(55, 3)
    assert not is_legal_move_token(57, 1)
    assert not is_legal_move_token(56, 2)

    print("Rules tests okay !")


if __name__ == "__main__":
    test_rules()
