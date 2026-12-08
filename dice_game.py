"""Sections 2.2–2.4 and 3.2. The state recurrence from the IA appendix.

Run this file for the exact fair-die comparison and the optimal decisions
on the first turn. Import solve() to access all 630 nonterminal states.
"""
from fractions import Fraction


TARGET = 20
TURNS = 3
SCORING_FACES = range(2, 7)
START = (0, 0, TURNS)
FAIR = Fraction(1, 6)


def value(states, b, s, t):
    """Return the probability, left derivative, and right derivative."""
    if b + s >= TARGET:
        return 1, 0, 0
    if t == 0:
        return 0, 0, 0
    return states[b, s, t][:3]


def solve(p, threshold=None, *, turn_thresholds=None):
    """Map each (b, s, t) to (win probability, left slope, right slope, action).

    With no threshold, choose the best action. A single threshold is applied
    on all turns. turn_thresholds=(14, 20, 20) supplies one per turn, in order.
    Pass a Fraction for exact arithmetic or a float for a numerical sweep.
    """
    if not 0 <= p <= 1:
        raise ValueError("Bust probability must be between 0 and 1.")
    if threshold is not None and turn_thresholds is not None:
        raise ValueError("Supply either a common threshold or turn thresholds.")
    if threshold is not None and threshold < 1:
        raise ValueError("A threshold must be positive.")
    if turn_thresholds is not None:
        if len(turn_thresholds) != TURNS or any(h < 1 for h in turn_thresholds):
            raise ValueError("Supply three positive thresholds in turn order.")

    q = (1 - p) / 5
    fifth = Fraction(1, 5) if isinstance(p, Fraction) else 0.2
    states = {}

    # Busting and banking reduce t. A scoring roll increases s.
    for t in range(1, TURNS + 1):
        first_turn_index = TURNS - t
        h = threshold if turn_thresholds is None else turn_thresholds[first_turn_index]
        for b in range(TARGET):
            for s in range(TARGET - b - 1, -1, -1):
                bust = value(states, b, 0, t - 1)
                safe = [value(states, b, s + k, t) for k in SCORING_FACES]
                safe_value, safe_left, safe_right = map(sum, zip(*safe))

                roll_win = p * bust[0] + q * safe_value
                # Product rule, using q'(p) = -1/5.
                roll_left = (
                    bust[0] - fifth * safe_value + p * bust[1] + q * safe_left
                )
                roll_right = (
                    bust[0] - fifth * safe_value + p * bust[2] + q * safe_right
                )
                roll = roll_win, roll_left, roll_right, "roll"
                bank = (*value(states, b + s, 0, t - 1), "bank")

                if s == 0:
                    choice = roll
                elif h is not None:
                    choice = bank if s >= h else roll
                elif roll[0] > bank[0]:
                    choice = roll
                elif bank[0] > roll[0]:
                    choice = bank
                else:
                    # Of tied branches, the smaller slope wins on the left
                    # and the larger slope wins on the right.
                    choice = (
                        roll_win,
                        min(roll_left, bank[1]),
                        max(roll_right, bank[2]),
                        "tie",
                    )
                states[b, s, t] = choice
    return states


def action_values(states, p, b, s, t):
    """Return (bank probability, roll probability) at a state with both actions."""
    if not (b + s < TARGET and s > 0 and t > 0):
        raise ValueError("Use a state where banking and rolling are both legal.")
    q = (1 - p) / 5
    bank = value(states, b + s, 0, t - 1)[0]
    roll = p * value(states, b, 0, t - 1)[0] + q * sum(
        value(states, b, s + k, t)[0] for k in SCORING_FACES
    )
    return bank, roll


def compare(p):
    """Compare the adaptive optimum with every fixed threshold from 1 to 20."""
    adaptive = solve(p)[START]
    fixed = {h: solve(p, h)[START] for h in range(1, TARGET + 1)}
    best = max(row[0] for row in fixed.values())
    winners = [h for h, row in fixed.items() if row[0] == best]
    left = min(fixed[h][1] for h in winners)
    right = max(fixed[h][2] for h in winners)
    return adaptive, best, left, right, winners, fixed


def gap(p):
    """Return (D(p), right derivative of D at p), as in the appendix."""
    adaptive, best, _, right, _, _ = compare(p)
    return adaptive[0] - best, adaptive[2] - right


def main():
    states = solve(FAIR)
    adaptive, best, _, _, winners, fixed = compare(FAIR)
    print("Section 2.2  State recurrence for the fair die")
    print("Nonterminal states:", len(states))
    print("V(12,5,2) =", states[12, 5, 2][0])
    print(f"V(0,0,3) = {adaptive[0]} = {float(adaptive[0]):.4%}")

    print("\nSections 2.3–2.4  Fixed thresholds")
    print(f"F_5(12,5,2) = {solve(FAIR, 5)[12, 5, 2][0]}")
    print("Maximum score with h=1 or h=2:", TURNS * max(SCORING_FACES))
    for h, row in fixed.items():
        print(f"h={h:2d}   {float(row[0]):8.4%}   {row[0]}")
    print(f"Best h: {winners}. Win probability: {float(best):.4%}")
    print(f"Adaptive advantage: {float(100 * (adaptive[0] - best)):.4f} pp")

    print("\nSection 4  Fair-die first-turn decisions")
    print("    s       Bank       Roll   Better move")
    for s in range(2, TARGET):
        bank, roll = action_values(states, FAIR, 0, s, TURNS)
        print(f"  {s:3d}  {float(bank):9.2%}  {float(roll):9.2%}   {states[0, s, TURNS][3]}")
    late_banks = [
        state for state, result in states.items()
        if state[2] in (1, 2) and result[3] == "bank"
    ]
    print("States that prefer banking on the last two turns:", len(late_banks))
    prescribed = solve(FAIR, turn_thresholds=(14, 20, 20))[START][0]
    print(f"Win probability with (14,20,20): {float(prescribed):.4%}")
    assert prescribed == adaptive[0]


if __name__ == "__main__":
    main()
