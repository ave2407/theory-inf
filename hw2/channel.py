# Начало сгенерированного фрагмента (OpenAI Codex).

from fractions import Fraction
from math import log2
from random import Random


def parse_fraction(text: str, name: str) -> Fraction:
    """Читает точную дробь прямо из строки."""
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"{name} должна быть дробью или десятичным числом") from exc


def parse_probability(text: str) -> Fraction:
    """Читает вероятность переворота бита и проверяет диапазон канала."""
    p = parse_fraction(text, "p")
    if not 0 < p < Fraction(1, 2):
        raise ValueError("p должна быть строго между 0 и 1/2")
    return p


def channel_capacity(p: Fraction) -> float:
    """Численно вычисляет пропускную способность канала 1 - h₂(p)."""
    value = float(p)
    if value == 0:
        return 1.0
    return 1 + value * log2(value) + (1 - value) * log2(1 - value)


def random_errors(n: int, p: Fraction, rng: Random) -> str:
    """Строит маску из n независимых битов с вероятностью единицы p."""
    numerator = p.numerator
    denominator = p.denominator
    # Для каждого бита ровно numerator из denominator исходов означают ошибку.
    return "".join("1" if rng.randrange(denominator) < numerator else "0" for _ in range(n))

# Конец сгенерированного фрагмента (OpenAI Codex).
