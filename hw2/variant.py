# Начало сгенерированного фрагмента (OpenAI Codex).

from fractions import Fraction


STUDENT_NUMBER = 2


class Variant:
    """Вычисляет параметры ДЗ №2 по номеру студента в списке."""

    def __init__(self, s: int) -> None:
        self.s = s
        self.r = 10 + s % 7
        self.n = 2 * self.r + 1 + s % 5
        self.k = self.n - self.r
        self.m = 5 + s % 4
        self.N = 2**self.m - 1
        probabilities = (Fraction(1, 100), Fraction(1, 50), Fraction(1, 30), Fraction(1, 20))
        self.p = probabilities[3 - s % 4]
        self.t = 2 + s % 3
        self.delta = 2 * self.t + 1
        self.epsilon = Fraction(1, 10**self.t)
        # Номер студента служит воспроизводимым seed по умолчанию.
        self.seed = s


DEFAULT_VARIANT = Variant(STUDENT_NUMBER)


def print_variant() -> None:
    for name, value in vars(DEFAULT_VARIANT).items():
        print(f"{name}={value}")

# Конец сгенерированного фрагмента (OpenAI Codex).
