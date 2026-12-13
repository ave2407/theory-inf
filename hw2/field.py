# Начало сгенерированного фрагмента (OpenAI Codex).

import json
from math import gcd
from pathlib import Path

from binary_poly import remainder, vector


POLYNOMIALS = Path(__file__).with_name("primitive_polynomials.json")


class Field:
    """Поле F_(2^m) в базисе 1, α, …, α^(m−1), где α — класс x."""

    def __init__(self, m: int, primitive: int) -> None:
        if not 3 <= m <= 10:
            raise ValueError("Степень поля m должна быть от 3 до 10")
        if primitive.bit_length() != m + 1 or primitive < 0:
            raise ValueError(f"Многочлен должен иметь степень {m}")
        for degree in range(1, m // 2 + 1):
            # У приводимого многочлена есть множитель степени не больше m/2.
            for divisor in range(1 << degree, 1 << (degree + 1)):
                if remainder(primitive, divisor) == 0:
                    raise ValueError("Многочлен приводим над F₂")

        self.m = m
        self.primitive = primitive
        self.size = 1 << m
        self.n = self.size - 1
        self.powers = []
        self.logs = [-1] * self.size
        value = 1
        for power in range(self.n):
            if self.logs[value] >= 0:
                raise ValueError("Корень α непримитивен: степени замкнулись раньше времени")
            self.powers.append(value)
            self.logs[value] = power
            value <<= 1  # Умножение на α = x.
            if value & self.size:
                value ^= primitive
        if value != 1:
            raise ValueError("Корень α непримитивен")

    def mul(self, left: int, right: int) -> int:
        """При умножении ненулевых элементов показатели степеней складываются."""
        if left == 0 or right == 0:
            return 0
        return self.powers[(self.logs[left] + self.logs[right]) % self.n]

    def div(self, left: int, right: int) -> int:
        """При делении ненулевых элементов показатели степеней вычитаются."""
        if right == 0:
            raise ValueError("Деление на нуль")
        if left == 0:
            return 0
        return self.powers[(self.logs[left] - self.logs[right]) % self.n]

    def sqrt(self, value: int) -> int:
        """Обращает удвоение показателя по модулю нечётного числа 2^m − 1."""
        if value == 0:
            return 0
        return self.powers[(self.logs[value] * (self.size // 2)) % self.n]

    def order(self, value: int) -> int:
        """Находит порядок α^i как N / НОД(N, i)."""
        if value == 0:
            raise ValueError("Мультипликативный порядок нуля не определён")
        return self.n // gcd(self.n, self.logs[value])

    def element(self, text: str) -> int:
        if text in ("0", "1"):
            return int(text)
        if len(text) == self.m and all(bit in "01" for bit in text):
            return int(text[::-1], 2)
        for prefix in ("a^", "α^", "alpha^"):
            if text.startswith(prefix):
                try:
                    power = int(text[len(prefix):])
                except ValueError:
                    break
                if 0 <= power < self.n:
                    return self.powers[power]
                break
        raise ValueError(f"Некорректный элемент поля: {text!r}. Ожидается {self.m} битов или a^i, 0 ≤ i < {self.n}")

    def describe(self, value: int) -> str:
        bits = vector(value, self.m)
        return f"{bits} (0)" if value == 0 else f"{bits} (α^{self.logs[value]})"


def field_from_config(m: int, path: Path = POLYNOMIALS) -> Field:
    if not 3 <= m <= 10:
        raise ValueError("Степень поля m должна быть от 3 до 10")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or type(data.get(str(m))) is not int:
        raise ValueError(f"В конфигурации нужен целочисленный многочлен для m={m}")
    return Field(m, data[str(m)])


def field_from_description(data: object) -> Field:
    if not isinstance(data, dict) or type(data.get("m")) is not int or type(data.get("primitive")) is not int:
        raise ValueError("Описание поля должно содержать целые m и primitive")
    return Field(data["m"], data["primitive"])

# Конец сгенерированного фрагмента (OpenAI Codex).
