# Начало сгенерированного фрагмента (OpenAI Codex).

from dataclasses import dataclass

from bch import BCHCode
from binary_poly import remainder
from lfsr import connection_attempts
from linear import xor_selected


@dataclass(frozen=True)
class Locator:
    connection: list[int]
    positions: list[int]

    @property
    def mask(self) -> int:
        return sum(1 << position for position in self.positions)


class BCHDecoder:
    def __init__(self, code: BCHCode) -> None:
        self.code = code
        self.terms = [
            [code.field.powers[j * i % code.n] for i in range(code.r)]
            for j in range(1, 2 * code.t + 1)
        ]

    def syndromes(self, word: int) -> list[int]:
        """Считает y(α^j) через остаток: g(α^j) = 0 для каждого j."""
        residue = remainder(word, self.code.g)
        return [xor_selected(residue, terms) for terms in self.terms]

    def locate(self, values: list[int]) -> tuple[Locator | None, str]:
        """Решает систему для C, затем ищет корни обращённого Λ."""
        field = self.code.field
        for length, result in connection_attempts(field, values, self.code.t):
            if result is None:
                continue
            coefficients, _ = result
            connection = [1] + coefficients
            positions = []
            if length:
                for index, root in enumerate(field.powers):
                    # Схема Горнера для Λ(X) = X^L + c₁ X^(L-1) + … + c_L.
                    value = 1
                    for coefficient in coefficients:
                        value = field.mul(value, root) ^ coefficient
                    if value == 0:
                        positions.append(index)
            if len(positions) != length:
                return None, f"найдено позиций: {len(positions)}, ожидалось: {length}"
            return Locator(connection, positions), ""
        return None, "нет совместной системы при L ≤ t"

    def decode(self, received: int) -> tuple[tuple[int, int] | None, str]:
        """Возвращает пару (исправленное слово, маска) либо причину отказа."""
        locator, reason = self.locate(self.syndromes(received))
        if locator is None:
            return None, reason
        error = locator.mask
        corrected = received ^ error
        if remainder(corrected, self.code.g):
            return None, "исправленное слово не делится на g"
        return (corrected, error), ""

# Конец сгенерированного фрагмента (OpenAI Codex).
