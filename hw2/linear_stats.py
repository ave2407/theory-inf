from fractions import Fraction
from math import comb

from linear import syndrome_columns


def minimum_distance(check: list[str]) -> int:
    columns = syndrome_columns(check)
    n = len(columns)
    weights = [n + 1] * (1 << len(check))
    weights[0] = 0
    distance = n + 1
    for column in columns:
        # Ненулевое кодовое слово: текущий столбец и предыдущие с таким же XOR.
        distance = min(distance, 1 + weights[column])

        # Читаем старую таблицу, чтобы каждый столбец можно было взять лишь раз.
        next_weights = weights.copy()
        for value, weight in enumerate(weights):
            neighbor = value ^ column
            if weight + 1 < next_weights[neighbor]:
                next_weights[neighbor] = weight + 1
        weights = next_weights
    return distance


def leader_spectrum(leaders: list[int], n: int) -> list[int]:
    counts = [0] * (n + 1)
    for leader in leaders:
        counts[leader.bit_count()] += 1
    return counts


def parse_probability(text: str) -> Fraction:
    try:
        p = Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("p должна быть дробью или десятичным числом") from exc
    if not 0 < p < Fraction(1, 2):
        raise ValueError("p должна быть строго между 0 и 1/2")
    return p


def error_probability(spectrum: list[int], p: Fraction) -> Fraction:
    n = len(spectrum) - 1
    success = Fraction(0)
    for weight, count in enumerate(spectrum):
        if count:
            success += count * p**weight * (1 - p) ** (n - weight)
    return 1 - success


def distance_bounds(n: int, r: int) -> tuple[int, int, int]:
    syndrome_count = 1 << r
    volume = 0
    hamming = 0
    for weight in range(n + 1):
        volume += comb(n, weight)
        if volume > syndrome_count:
            break
        hamming = 2 * weight + 2

    volume = 0
    existence = 2
    for distance in range(2, n + 1):
        volume += comb(n - 1, distance - 2)
        if volume >= syndrome_count:
            break
        existence = distance
    return hamming, r + 1, existence
