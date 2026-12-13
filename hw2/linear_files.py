# Начало сгенерированного фрагмента (OpenAI Codex).

import json
from pathlib import Path


def check_bits(bits: str, length: int, name: str) -> None:
    if len(bits) != length or any(bit not in "01" for bit in bits):
        raise ValueError(f"{name}: ожидается строка из {length} битов")


def validate_generator(rows: list[str]) -> None:
    if not isinstance(rows, list) or not rows or not all(isinstance(row, str) for row in rows):
        raise ValueError("Ожидается непустая матрица G из строк")
    k = len(rows)
    n = len(rows[0])
    if k >= n:
        raise ValueError("В матрице G должно быть 1 ≤ k < n")
    for index, row in enumerate(rows):
        check_bits(row, n, f"Строка {index + 1} матрицы G")
        # В систематическом коде первые k столбцов образуют единичную матрицу.
        identity_row = "0" * index + "1" + "0" * (k - index - 1)
        if row[:k] != identity_row:
            raise ValueError("Первые k столбцов G должны образовывать единичную матрицу")


def read_generator(path: Path) -> list[str]:
    rows = path.read_text(encoding="utf-8").splitlines()
    validate_generator(rows)
    return rows


def write_code(path: Path, generator: list[str], leaders: list[int]) -> None:
    description = {"generator": generator, "leaders": leaders}
    path.write_text(json.dumps(description) + "\n", encoding="utf-8")


def read_code(path: Path) -> tuple[list[str], list[int]]:
    description = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(description, dict):
        raise ValueError("Ожидается описание кода в формате JSON")
    generator = description.get("generator")
    validate_generator(generator)
    n = len(generator[0])
    r = n - len(generator)
    if r > 16:
        raise ValueError("Для таблицы синдромов допустимо не более 16 проверочных строк")

    leaders = description.get("leaders")
    limit = 1 << n
    if (
        not isinstance(leaders, list)
        or len(leaders) != 1 << r
        or leaders[0] != 0
        or any(type(leader) is not int or not 0 <= leader < limit for leader in leaders)
    ):
        raise ValueError("В описании кода некорректная таблица синдромов")
    return generator, leaders

# Конец сгенерированного фрагмента (OpenAI Codex).
