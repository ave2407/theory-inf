# Начало сгенерированного фрагмента (OpenAI Codex).

from fractions import Fraction
from math import comb
from random import Random

from channel import random_errors
from linear import build_syndrome_table, parity_check_matrix, random_generator, syndrome_columns, xor_selected


def minimum_distance(check: list[str]) -> int:
    """Ищет минимальное непустое множество столбцов H с нулевой XOR-суммой."""
    columns = syndrome_columns(check)
    n = len(columns)
    # weights[s] — сколько минимум уже просмотренных столбцов дают синдром s.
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
    """Считает, сколько лидеров имеют вес 0, 1, …, n."""
    counts = [0] * (n + 1)
    for leader in leaders:
        counts[leader.bit_count()] += 1
    return counts


def error_probability(spectrum: list[int], p: Fraction) -> Fraction:
    """Считает 1 минус суммарную вероятность ошибок, совпавших с лидерами."""
    n = len(spectrum) - 1
    success = Fraction(0)
    for weight, count in enumerate(spectrum):
        if count:
            # У каждой маски веса weight одна и та же вероятность.
            success += count * p**weight * (1 - p) ** (n - weight)
    return 1 - success


def rate_results(n: int, p: Fraction, seed: int) -> list[tuple[int, Fraction]]:
    """Считает точную вероятность ошибки одного случайного кода для каждого k."""
    if n < 2:
        raise ValueError("Для подбора скорости требуется n ≥ 2")

    results = []
    for r in range(1, min(n - 1, 16) + 1):
        k = n - r
        # random_generator каждый раз начинает с того же seed.
        generator = random_generator(n, k, seed)
        leaders = build_syndrome_table(parity_check_matrix(generator))
        spectrum = leader_spectrum(leaders, n)
        results.append((k, error_probability(spectrum, p)))
    return results


def simulate_linear(generator: list[str], leaders: list[int], count: int, p: Fraction, seed: int) -> int:
    """Кодирует случайные сообщения, передаёт их и считает ошибки декодера."""
    if count < 1:
        raise ValueError("Число сообщений должно быть положительным")
    k = len(generator)
    n = len(generator[0])
    # Строки печатаются старшим битом вперёд, а xor_selected нумерует с младшего.
    rows = [int(row, 2) for row in reversed(generator)]
    columns = syndrome_columns(parity_check_matrix(generator))[::-1]
    rng = Random(seed)
    failures = 0
    for _ in range(count):
        word = xor_selected(rng.getrandbits(k), rows)
        received = word ^ int(random_errors(n, p, rng), 2)
        syndrome = xor_selected(received, columns)
        corrected = received ^ leaders[syndrome]
        failures += corrected != word
    return failures


def prange_bound(n: int, r: int, w: int) -> tuple[int, Fraction, int, Fraction]:
    """Оценивает число итераций Пранжа и размер таблицы лидеров."""
    if not 1 <= r < n or not 0 <= w <= r:
        raise ValueError("Для оценки Пранжа нужны 1 ≤ r < n и 0 ≤ w ≤ r")
    rows = 2**r
    iterations = Fraction(comb(n, w), comb(r, w))
    return rows, iterations, n * rows, iterations * r**2 * n


def distance_bounds(n: int, r: int) -> tuple[int, int, int]:
    """Возвращает границы Хэмминга, Синглтона и Варшамова — Гильберта."""
    syndrome_count = 1 << r
    volume = 0
    hamming = 0
    # Для исправления weight ошибок всем маскам веса до weight нужны разные синдромы.
    for weight in range(n + 1):
        volume += comb(n, weight)
        if volume > syndrome_count:
            break
        hamming = 2 * weight + 2

    volume = 0
    existence = 2
    # Пока сумма меньше 2^r, гарантировано существование кода с данным расстоянием.
    for distance in range(2, n + 1):
        volume += comb(n - 1, distance - 2)
        if volume >= syndrome_count:
            break
        existence = distance
    return hamming, r + 1, existence

# Конец сгенерированного фрагмента (OpenAI Codex).
