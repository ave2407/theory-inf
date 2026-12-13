# Начало сгенерированного фрагмента (OpenAI Codex).

import json
from dataclasses import dataclass
from pathlib import Path

from binary_poly import multiply, remainder, vector
from field import Field, field_from_description


@dataclass(frozen=True)
class BCHCode:
    field: Field
    t: int
    g: int

    @property
    def n(self) -> int:
        return self.field.n

    @property
    def r(self) -> int:
        return self.g.bit_length() - 1

    @property
    def k(self) -> int:
        return self.n - self.r

    def encode(self, message: int) -> int:
        """Сдвигает сообщение на r позиций и дописывает остаток от деления на g."""
        shifted = message << self.r
        return shifted ^ remainder(shifted, self.g)


def cyclotomic_class(j: int, n: int) -> list[int]:
    """Выписывает класс j последовательным удвоением показателя по модулю n."""
    exponents = [j]
    value = 2 * j % n
    while value != j:
        exponents.append(value)
        value = 2 * value % n
    return exponents


def minimal_polynomial(field: Field, exponents: list[int]) -> int:
    """Перемножает (x + α^i) по классу сопряжённых показателей i."""
    coefficients = [1]
    for exponent in exponents:
        root = field.powers[exponent]
        product = [0] * (len(coefficients) + 1)
        for index, coefficient in enumerate(coefficients):
            product[index] ^= field.mul(coefficient, root)
            product[index + 1] ^= coefficient
        coefficients = product
    if any(coefficient not in (0, 1) for coefficient in coefficients):
        raise ValueError("Минимальный многочлен должен иметь двоичные коэффициенты")
    return sum(coefficient << index for index, coefficient in enumerate(coefficients))


def build_bch(field: Field, t: int) -> tuple[BCHCode, list[tuple[int, list[int], int, int | None]]]:
    """Находит g как произведение различных минимальных многочленов."""
    if t < 1 or 2 * t >= field.n:
        raise ValueError(f"Для кода БЧХ нужны t ≥ 1 и 2t < {field.n}")
    classes = {}
    entries = []
    generator = 1
    for j in range(1, 2 * t, 2):
        exponents = cyclotomic_class(j, field.n)
        key = min(exponents)
        if key in classes:
            first, poly = classes[key]
            entries.append((j, exponents, poly, first))
        else:
            poly = minimal_polynomial(field, exponents)
            classes[key] = (j, poly)
            entries.append((j, exponents, poly, None))
            generator = multiply(generator, poly)
    code = BCHCode(field, t, generator)
    if code.k < 1:
        raise ValueError("Код БЧХ имеет K < 1")
    return code, entries


def spectrum(code: BCHCode) -> list[int]:
    """Перебирает кодовые слова по коду Грея: между шагами меняется один бит."""
    if code.k > 21:
        raise ValueError("Весовой спектр вычисляется только при K ≤ 21")
    basis = [code.encode(1 << i) for i in range(code.k)]
    counts = [0] * (code.n + 1)
    counts[0] = 1
    word = 0
    for step in range(1, 1 << code.k):
        bit = (step & -step).bit_length() - 1
        word ^= basis[bit]
        counts[word.bit_count()] += 1
    return counts


def remainder_matrix(code: BCHCode) -> list[str]:
    """Столбец i содержит коэффициенты остатка x^i по модулю g."""
    columns = [vector(remainder(1 << i, code.g), code.r) for i in range(code.n)]
    return ["".join(row) for row in zip(*columns, strict=True)]


def write_bch(path: Path, code: BCHCode) -> None:
    description = {
        "m": code.field.m, "primitive": code.field.primitive, "t": code.t,
        "N": code.n, "K": code.k, "g": code.g,
    }
    path.write_text(json.dumps(description) + "\n", encoding="utf-8")


def read_bch(path: Path) -> BCHCode:
    data = json.loads(path.read_text(encoding="utf-8"))
    field = field_from_description(data)
    if any(type(data.get(name)) is not int for name in ("t", "N", "K", "g")):
        raise ValueError("Описание кода БЧХ должно содержать целые t, N, K и g")
    code, _ = build_bch(field, data["t"])
    if (code.n, code.k, code.g) != (data["N"], data["K"], data["g"]):
        raise ValueError("N, K или g не соответствуют параметрам кода БЧХ")
    return code

# Конец сгенерированного фрагмента (OpenAI Codex).
