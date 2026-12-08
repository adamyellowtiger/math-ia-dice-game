"""Sections 3–4. Reproduce the decision switch, slopes, and numerical peak.

Run this file to print the results and write the grid data for Figure 1.
"""
import csv
from pathlib import Path

from dice_game import FAIR, TARGET, action_values, compare, gap, solve
from single_turn import S, h20_probability


GRID_FILE = Path(__file__).with_name("bust_probability_grid.csv")


def bisect_zero(function, low, high, steps=30):
    """Refine an interval whose endpoint values have opposite signs."""
    low_value = function(low)
    high_value = function(high)
    if low_value * high_value >= 0:
        raise ValueError("The endpoint values must have opposite signs.")
    for _ in range(steps):
        mid = (low + high) / 2
        mid_value = function(mid)
        if mid_value == 0:
            return mid
        if (mid_value > 0) == (low_value > 0):
            low, low_value = mid, mid_value
        else:
            high = mid
    return (low + high) / 2


def bank_and_roll_at_18(p, turns):
    u = S(p, 20)
    if turns == 2:
        return 1 - p, (1 - p) + p * u
    if turns == 3:
        return 1 - p**2, 1 - p * (1 - u) ** 2
    raise ValueError("The comparison in Section 3.1 uses two or three turns.")


def bank_advantage_at_18(p):
    """Bank minus roll at (0,18,3)."""
    return p * ((1 - S(p, 20)) ** 2 - p)


def sensitivity_grid():
    """Compute A, F, D, their one-sided gap slopes, and the winning h values."""
    rows = []
    for i in range(1001):
        p = i / 1000
        adaptive, fixed, left, right, winners, _ = compare(p)
        rows.append({
            "p": p,
            "adaptive": adaptive[0],
            "fixed": fixed,
            "advantage": adaptive[0] - fixed,
            "gap_left_slope": adaptive[1] - left,
            "gap_right_slope": adaptive[2] - right,
            "best_thresholds": " ".join(str(h) for h in winners),
        })
    return rows


def write_grid(rows, destination=GRID_FILE):
    with destination.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main():
    q = (1 - FAIR) / 5
    print("Section 3  The single-turn check")
    adaptive, best, left, right, _, fixed = compare(FAIR)
    print("p =", FAIR, "q =", q)
    print("S_(1/6)(20) =", S(FAIR, 20))
    print(f"F_(1/6),20 = {h20_probability(FAIR)} = {float(h20_probability(FAIR)):.4%}")
    assert h20_probability(FAIR) == fixed[20][0]

    print("\nSection 3.1  Bank or roll with 18 unbanked points")
    states = solve(FAIR)
    for t in (2, 3):
        bank, roll = bank_and_roll_at_18(FAIR, t)
        print(f"(0,18,{t}): bank = {float(bank):.2%}, roll = {float(roll):.2%}")
        assert (bank, roll) == action_values(states, FAIR, 0, 18, t)

    # Check the extra chance from continuing for every nonterminal
    # two-turn state in which banking is allowed, using the fair die.
    for b in range(TARGET):
        for s in range(1, TARGET - b):
            first_attempt = S(FAIR, TARGET - b - s)
            extra = (1 - first_attempt) * S(FAIR, TARGET - b)
            bank, roll = action_values(states, FAIR, b, s, 2)
            assert bank == first_attempt and roll == first_attempt + extra
            assert extra > 0

    for p in (0.04, 0.05):
        print(f"At p={p:.2f}, bank minus roll = {bank_advantage_at_18(p):+.8f}")
    switch = bisect_zero(bank_advantage_at_18, 0.04, 0.05)
    print(f"Bank/roll decision switch at (0,18,3): p = {switch:.8f}")

    print("\nSections 3.2–3.3  Derivatives")
    short_target = (1 - FAIR) * (5 - FAIR) / 5
    short_target_slope = (-6 + 2 * FAIR) / 5
    assert S(FAIR, 3) == short_target
    assert short_target_slope == solve(FAIR)[17, 0, 1][2]
    print("S_(1/6)(3) =", short_target)
    print("Derivative of S_p(3) at p=1/6 =", short_target_slope)
    a_slope = adaptive[2]
    f_slope = right
    d_slope = a_slope - f_slope
    assert adaptive[1] == a_slope and left == f_slope
    print(f"A'(1/6) = {float(a_slope):.8f}")
    print(f"F'(1/6) = {float(f_slope):.8f}")
    print(f"D'(1/6) = {float(d_slope):.8f}")
    change = 0.01 * float(d_slope)
    print(f"Predicted change when p rises by 0.01: {change:.6f}, or {100 * change:.2f} pp")

    print("\nSection 3.3  Grid and peak")
    rows = sensitivity_grid()
    write_grid(rows)
    grid_peak = max(rows, key=lambda row: row["advantage"])
    h20_always_best = all("20" in row["best_thresholds"].split() for row in rows)
    print(f"h=20 best or tied on all {len(rows)} grid points: {h20_always_best}")
    print(f"Grid peak: p={grid_peak['p']:.3f}, gap={100 * grid_peak['advantage']:.4f} pp")

    def gap_right_slope(p):
        return gap(p)[1]

    lo, hi = 0.302, 0.303
    print(f"D'(0.302) ≈ {gap_right_slope(lo):+.9f}")
    print(f"D'(0.303) ≈ {gap_right_slope(hi):+.9f}")
    peak = bisect_zero(gap_right_slope, lo, hi)
    advantage, _ = gap(peak)
    print(f"Refined peak: p={peak:.8f}, D(p)={advantage:.8f} ({100 * advantage:.4f} pp)")

    print("\nSection 4  Endpoint and high-bust checks")
    for p in (0.0, 0.6, 1.0):
        row = rows[round(1000 * p)]
        print(f"p={p:.2f}: A={row['adaptive']:.4%}, F={row['fixed']:.4%}, "
              f"gap={100 * row['advantage']:.4f} pp")
    print("\nFigure data written to", GRID_FILE)


if __name__ == "__main__":
    main()
