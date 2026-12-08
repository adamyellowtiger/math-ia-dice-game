"""Section 3. Recursively evaluate S_p(d), with exact fractions if desired.

Example: python single_turn.py --p 1/6 --d 20
"""
import argparse
from fractions import Fraction
from functools import cache

from dice_game import SCORING_FACES, TARGET, TURNS


@cache
def S(p, d):
    """Probability of gaining at least d points before a bust in one turn."""
    if not 0 <= p <= 1:
        raise ValueError("Bust probability must be between 0 and 1.")
    if d <= 0:
        return Fraction(1) if isinstance(p, Fraction) else 1.0
    q = (1 - p) / 5
    # A 1 ends the attempt, so that branch contributes zero.
    return q * sum(S(p, d - k) for k in SCORING_FACES)


def h20_probability(p):
    """Three independent chances to reach 20 from zero."""
    return 1 - (1 - S(p, TARGET)) ** TURNS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--p", type=Fraction, default=Fraction(1, 6))
    parser.add_argument("--d", type=int, default=20)
    args = parser.parse_args()
    print(f"p = {args.p}, q = {(1 - args.p) / 5}")
    for d in range(min(0, args.d), max(0, args.d) + 1):
        win = S(args.p, d)
        print(f"S_p({d:2d}) = {str(win):>18s}  {float(win):.6%}")
    print(f"F_p,20(0,0,3) = 1 - (1 - S_p(20))^3 = {float(h20_probability(args.p)):.4%}")


if __name__ == "__main__":
    main()
