# Начало сгенерированного фрагмента (OpenAI Codex).

from collections import deque
from random import Random


def xor_bits(left: str, right: str) -> str:
    """Складывает две строки битов покоординатно по модулю 2."""
    return "".join(str(int(a) ^ int(b)) for a, b in zip(left, right, strict=True))


def xor_selected(mask: int, values: list[int]) -> int:
    """Складывает values[i] для установленных битов i, считая от младшего."""
    result = 0
    while mask:
        bit = mask & -mask
        result ^= values[bit.bit_length() - 1]
        mask ^= bit
    return result


def encode(message: str, generator: list[str]) -> str:
    """Считает uG: складывает строки G, которым в сообщении u соответствуют единицы."""
    codeword = "0" * len(generator[0])
    for bit, row in zip(message, generator, strict=True):
        if bit == "1":
            codeword = xor_bits(codeword, row)
    return codeword


def random_generator(n: int, k: int, seed: int) -> list[str]:
    """Строит G = (I_k | P), где каждый бит правого блока P случаен."""
    if not 1 <= k < n:
        raise ValueError("Для построения G требуется 1 ≤ k < n")
    r = n - k
    if r > 16:
        raise ValueError("Для таблицы синдромов допустимо не более 16 проверочных строк")

    rng = Random(seed)
    generator = []
    for index in range(k):
        identity_row = "0" * index + "1" + "0" * (k - index - 1)
        parity_row = "".join(str(rng.randrange(2)) for _ in range(r))
        generator.append(identity_row + parity_row)
    return generator


def parity_check_matrix(generator: list[str]) -> list[str]:
    """Строит H = (P^T | I_r) из G = (I_k | P), чтобы G H^T = 0."""
    k = len(generator)
    r = len(generator[0]) - k
    check = []
    for index in range(r):
        transposed_row = "".join(row[k + index] for row in generator)
        identity_row = "0" * index + "1" + "0" * (r - index - 1)
        check.append(transposed_row + identity_row)
    return check


def syndrome_columns(check: list[str]) -> list[int]:
    """Записывает столбцы H числами, чтобы складывать столбцы одним XOR."""
    return [int("".join(column), 2) for column in zip(*check, strict=True)]


def syndrome(bits: str, columns: list[int]) -> int:
    """Считает H y^T: складывает столбцы H на единичных позициях слова y."""
    value = 0
    for bit, column in zip(bits, columns, strict=True):
        if bit == "1":
            value ^= column
    return value


def build_syndrome_table(check: list[str]) -> list[int]:
    """Находит для каждого синдрома маску с наименьшим числом единиц."""
    r = len(check)
    if not 1 <= r <= 16:
        raise ValueError("Для таблицы синдромов нужно от 1 до 16 проверочных строк")

    columns = syndrome_columns(check)
    n = len(columns)
    leaders = [-1] * (1 << r)
    leaders[0] = 0
    queue = deque([0])
    while queue:
        current = queue.popleft()
        # Очередь рассматривает ошибки по весу. Первая найденная маска минимальна.
        for index, column in enumerate(columns):
            neighbor = current ^ column
            if leaders[neighbor] == -1:
                flipped_bit = 1 << (n - 1 - index)
                leaders[neighbor] = leaders[current] ^ flipped_bit
                queue.append(neighbor)
    if -1 in leaders:
        raise ValueError("Проверочная матрица H должна иметь полный ранг")
    return leaders


def decode(received: str, columns: list[int], leaders: list[int]) -> tuple[int, str, str]:
    """Находит лидера по синдрому y и исправляет слово через XOR с этой маской."""
    value = syndrome(received, columns)
    error = format(leaders[value], f"0{len(received)}b")
    return value, error, xor_bits(received, error)

# Конец сгенерированного фрагмента (OpenAI Codex).
