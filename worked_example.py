"""Sections 2.1 and 2.3. Reproduce the original hand calculation with fractions."""
from fractions import Fraction

from dice_game import FAIR, action_values, solve
from single_turn import S


def main():
    # Banking from (12,5,2) takes us to (17,0,1). Four faces win
    # immediately. A 2 leaves one more scoring roll to make.
    bank_win = Fraction(4, 6) + FAIR * Fraction(5, 6)
    print("Bank at (12,5,2):")
    print("V(17,2,1) =", S(FAIR, 1))
    print("V(17,0,1) = 4/6 + (1/6)(5/6) =", bank_win)

    # The individual last-turn states in the original expansion.
    v_7 = Fraction(5, 6)
    v_6 = Fraction(5, 6)
    v_5 = (v_7 + 4) / 6
    v_4 = (v_6 + v_7 + 3) / 6
    for s, result in [(7, v_7), (6, v_6), (5, v_5), (4, v_4)]:
        print(f"V(12,{s},1) =", result)

    # This is the two-roll expansion on page 4 of the submitted PDF.
    immediate_wins = sum(range(1, 6))
    last_turn = (v_4 + 2 * v_5 + 3 * v_6 + 4 * v_7 + immediate_wins) / 36
    print(f"Immediate-win term: 1+2+3+4+5 = {immediate_wins}")
    print(f"V(12,0,1) = {last_turn * 1296}/1296 = {last_turn}")
    print("Check with S_(1/6)(8):", S(FAIR, 8))
    assert last_turn == S(FAIR, 8)

    # After an initial 2 the player has 19 in total, with two turns left.
    bank_after_two = Fraction(5, 6)
    roll_after_two = Fraction(5, 6) + FAIR * last_turn
    next_win = max(bank_after_two, roll_after_two)
    print("\nAt (12,7,2) after rolling a 2:")
    print("Bank =", bank_after_two, "Roll =", roll_after_two)
    print("V(12,7,2) =", next_win)

    # From the original state: bust, roll a 2, or win on faces 3 through 6.
    roll_win = FAIR * last_turn + FAIR * next_win + Fraction(4, 6)
    assert roll_win == (29 + 7 * last_turn) / 36
    optimal = max(bank_win, roll_win)
    print("\nAt (12,5,2):")
    print(f"B(12,5,2) = {bank_win} = {float(bank_win):.2%}")
    print(f"R(12,5,2) = {roll_win} = {float(roll_win):.2%}")
    print(f"V(12,5,2) = {optimal} = {float(optimal):.4f}. Best action: roll.")

    states = solve(FAIR)
    assert (bank_win, roll_win) == action_values(states, FAIR, 12, 5, 2)
    assert optimal == states[12, 5, 2][0]
    fixed = solve(FAIR, threshold=5)[12, 5, 2]
    print(f"F_5(12,5,2) = {fixed[0]}. Action under h=5: {fixed[3]}.")
    assert fixed[0] == bank_win


if __name__ == "__main__":
    main()
