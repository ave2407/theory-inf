# Начало сгенерированного фрагмента (OpenAI Codex).

import json
from fractions import Fraction
from math import comb
from pathlib import Path
from random import Random

from bch import BCHCode, remainder_matrix
from bch_decoder import BCHDecoder
from binary_poly import read_vector, vector
from channel import random_errors
from linear import build_syndrome_table, syndrome_columns, xor_selected


def send_text(code: BCHCode, data: bytes, p: Fraction, seed: int) -> list[str]:
    """Читает байты старшим битом вперёд и дополняет последний блок нулями справа."""
    data.decode("utf-8")  # Проверка перед кодированием и записью результата.
    bits = "".join(f"{byte:08b}" for byte in data)
    rng = Random(seed)
    received = []
    for start in range(0, len(bits), code.k):
        message = bits[start:start + code.k].ljust(code.k, "0")
        word = code.encode(int(message[::-1], 2))
        error = random_errors(code.n, p, rng)
        received_bits = vector(word ^ int(error[::-1], 2), code.n)
        received.append(received_bits)
        print(f"Блок {len(received)}: u={message}, c={vector(word, code.n)}, e={error}, y={received_bits}")
    return received


def receive_text(code: BCHCode, received: list[int], byte_count: int) -> bytes:
    """Собирает информационные позиции и убирает дополнение по длине из заголовка."""
    decoder = BCHDecoder(code)
    messages = []
    for index, word in enumerate(received, 1):
        correction, reason = decoder.decode(word)
        if correction is None:
            corrected = word
            outcome = f"отказ ({reason}), маска и кодовое слово не найдены"
        else:
            corrected, error = correction
            status = "исправлено" if error else "без изменений"
            outcome = f"{status}, e'={vector(error, code.n)}, c'={vector(corrected, code.n)}"
        message = vector(corrected >> code.r, code.k)
        messages.append(message)
        print(f"Блок {index}: y={vector(word, code.n)}, {outcome}, u={message}")
    bits = "".join(messages)[:8 * byte_count]
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))


def read_received(path: Path, code: BCHCode) -> tuple[int, list[int]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Ожидается JSON с размером исходного текста и принятыми блоками")
    byte_count = data.get("byte_count")
    received = data.get("received")
    if type(byte_count) is not int or byte_count < 0 or not isinstance(received, list):
        raise ValueError("Ожидаются неотрицательное byte_count и список received")
    if len(received) != (8 * byte_count + code.k - 1) // code.k:
        raise ValueError("Число блоков не соответствует заголовку")
    if not all(isinstance(bits, str) for bits in received):
        raise ValueError("Принятые блоки должны быть строками из битов")
    return byte_count, [read_vector(bits, code.n, "Принятый вектор") for bits in received]


def tail_probability(n: int, t: int, p: Fraction) -> Fraction:
    """Считает вероятность более t ошибок как дополнение биномиальной суммы."""
    return 1 - sum(comb(n, weight) * p**weight * (1 - p)**(n - weight) for weight in range(t + 1))


def simulate_bch(code: BCHCode, count: int, p: Fraction, seed: int) -> tuple[int, int, int, int, int | None]:
    """Передаёт одни и те же блоки обоим декодерам и сверяет каждый исход."""
    if count < 1:
        raise ValueError("Число блоков должно быть положительным")
    decoder = BCHDecoder(code)
    rng = Random(seed)
    success = refusals = miscorrections = mismatches = 0
    table_failures = None
    if code.n <= 255 and code.r <= 16:
        check = remainder_matrix(code)
        leaders = build_syndrome_table(check)
        columns = syndrome_columns(check)
        # Таблица из 2.1 хранит левый бит старшим, БЧХ хранит его младшим.
        leaders = [int(vector(leader, code.n), 2) for leader in leaders]
        table_failures = 0

    for _ in range(count):
        word = code.encode(rng.getrandbits(code.k))
        mask = int(random_errors(code.n, p, rng)[::-1], 2)
        received = word ^ mask
        correction, _ = decoder.decode(received)
        if correction is None:
            refusals += 1
            failed = True
        else:
            failed = correction[0] != word
            miscorrections += failed
            success += not failed
        above_radius = mask.bit_count() > code.t
        mismatches += failed != above_radius
        if table_failures is not None:
            leader = leaders[xor_selected(received, columns)]
            table_failures += (received ^ leader) != word
    return success, refusals, miscorrections, mismatches, table_failures

# Конец сгенерированного фрагмента (OpenAI Codex).
