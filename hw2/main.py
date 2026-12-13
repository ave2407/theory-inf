import argparse
from pathlib import Path

from linear import encode, xor_bits


def check_bits(bits: str, length: int, name: str) -> None:
    if len(bits) != length or any(bit not in "01" for bit in bits):
        raise ValueError(f"{name}: ожидается строка из {length} битов")


def read_generator(path: Path) -> list[str]:
    rows = path.read_text(encoding="utf-8").splitlines()
    if not rows:
        raise ValueError("Матрица G пуста")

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
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="ДЗ №2. Помехоустойчивое кодирование")
    commands = parser.add_subparsers(dest="command", required=True)
    encode_command = commands.add_parser("encode", help="Закодировать сообщение")
    encode_command.add_argument("generator", type=Path, help="Файл с матрицей G")
    encode_command.add_argument("message", help="Информационные биты")
    encode_command.add_argument("--error", help="Вектор ошибок")
    args = parser.parse_args()

    try:
        generator = read_generator(args.generator)
        n = len(generator[0])
        check_bits(args.message, len(generator), "Сообщение")
        error = args.error if args.error is not None else "0" * n
        check_bits(error, n, "Вектор ошибок")

        codeword = encode(args.message, generator)
        received = xor_bits(codeword, error)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")

    print(f"Кодовое слово: {codeword}")
    print(f"Вектор ошибок: {error}")
    print(f"Принято: {received}")


if __name__ == "__main__":
    main()
