from fractions import Fraction
from random import Random


def parse_probability(text: str) -> Fraction:
    try:
        p = Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("p должна быть дробью или десятичным числом") from exc
    if not 0 < p < Fraction(1, 2):
        raise ValueError("p должна быть строго между 0 и 1/2")
    return p


def random_errors(n: int, p: Fraction, rng: Random) -> str:
    numerator = p.numerator
    denominator = p.denominator
    # Для каждого бита ровно numerator из denominator исходов означают ошибку.
    return "".join("1" if rng.randrange(denominator) < numerator else "0" for _ in range(n))
