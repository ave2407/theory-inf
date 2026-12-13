# Начало сгенерированного фрагмента (OpenAI Codex).

from linear_files import check_bits


def remainder(polynomial: int, divisor: int) -> int:
    """Делит над F₂, убирая старший член сдвинутым делителем через XOR."""
    if divisor <= 0:
        raise ValueError("Делитель должен быть ненулевым двоичным многочленом")
    while polynomial.bit_length() >= divisor.bit_length():
        shift = polynomial.bit_length() - divisor.bit_length()
        polynomial ^= divisor << shift
    return polynomial


def multiply(left: int, right: int) -> int:
    """Умножает двоичные многочлены без взятия остатка."""
    result = 0
    while right:
        if right & 1:
            result ^= left
        left <<= 1
        right >>= 1
    return result


def polynomial_text(polynomial: int) -> str:
    terms = []
    for degree in reversed(range(polynomial.bit_length())):
        if polynomial & (1 << degree):
            terms.append("1" if degree == 0 else "x" if degree == 1 else f"x^{degree}")
    return " + ".join(terms) or "0"


def vector(value: int, width: int) -> str:
    """Печатает коэффициенты от постоянного члена к старшему."""
    return format(value, f"0{width}b")[::-1]


def read_vector(bits: str, width: int, name: str) -> int:
    check_bits(bits, width, name)
    return int(bits[::-1], 2)

# Конец сгенерированного фрагмента (OpenAI Codex).
