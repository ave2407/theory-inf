# Начало сгенерированного фрагмента (OpenAI Codex).

from field import Field


def solve(field: Field, rows: list[list[int]], variables: int) -> tuple[list[int], bool] | None:
    """Решает расширенную систему методом Гаусса над полем."""
    pivots = []
    for column in range(variables):
        rank = len(pivots)
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        divisor = rows[rank][column]
        for j in range(column, variables + 1):
            rows[rank][j] = field.div(rows[rank][j], divisor)
        for i in range(rank + 1, len(rows)):
            factor = rows[i][column]
            if factor:
                for j in range(column, variables + 1):
                    rows[i][j] ^= field.mul(factor, rows[rank][j])
        pivots.append(column)

    if any(row[-1] for row in rows[len(pivots):]):
        return None
    solution = [0] * variables  # Свободные переменные выбираем равными нулю.
    for rank in reversed(range(len(pivots))):
        column = pivots[rank]
        value = rows[rank][-1]
        for j in range(column + 1, variables):
            value ^= field.mul(rows[rank][j], solution[j])
        solution[column] = value
    return solution, len(pivots) < variables


def connection_attempts(field: Field, sequence: list[int], limit: int):
    """Пробует длины L по порядку до первой совместной системы."""
    for length in range(limit + 1):
        rows = [
            [sequence[j - i] for i in range(1, length + 1)] + [sequence[j]]
            for j in range(length, len(sequence))
        ]
        result = solve(field, rows, length)
        yield length, result
        if result is not None:
            return

# Конец сгенерированного фрагмента (OpenAI Codex).
