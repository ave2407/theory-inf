from fractions import Fraction


STUDENT_NUMBER = 2


def variant_parameters(s: int) -> dict[str, int | Fraction]:
    """Вычисляет параметры ДЗ №2 по номеру студента в списке."""
    r = 10 + s % 7
    n = 2 * r + 1 + s % 5
    m = 5 + s % 4
    t = 2 + s % 3
    probabilities = (Fraction(1, 100), Fraction(1, 50), Fraction(1, 30), Fraction(1, 20))
    return {
        "s": s,
        "r": r,
        "n": n,
        "k": n - r,
        "m": m,
        "N": 2**m - 1,
        "p": probabilities[3 - s % 4],
        "t": t,
        "delta": 2 * t + 1,
        "epsilon": Fraction(1, 10**t),
    }


def print_variant() -> None:
    for name, value in variant_parameters(STUDENT_NUMBER).items():
        print(f"{name}={value}")
