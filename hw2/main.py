import argparse
import json
from pathlib import Path

from linear import (
    build_syndrome_table,
    decode,
    encode,
    parity_check_matrix,
    syndrome,
    syndrome_columns,
    xor_bits,
)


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


def run_build(args: argparse.Namespace) -> None:
    generator = read_generator(args.generator)
    check = parity_check_matrix(generator)
    leaders = build_syndrome_table(check)
    description = {"generator": generator, "leaders": leaders}
    args.output.write_text(json.dumps(description) + "\n", encoding="utf-8")

    print("Проверочная матрица H")
    print("\n".join(check))
    print(f"Число синдромов: {len(leaders)}")


def run_encode(args: argparse.Namespace) -> None:
    generator = read_generator(args.generator)
    n = len(generator[0])
    check_bits(args.message, len(generator), "Сообщение")
    error = args.error if args.error is not None else "0" * n
    check_bits(error, n, "Вектор ошибок")

    codeword = encode(args.message, generator)
    received = xor_bits(codeword, error)
    print(f"Кодовое слово: {codeword}")
    print(f"Вектор ошибок: {error}")
    print(f"Принято: {received}")


def run_decode(args: argparse.Namespace) -> None:
    description = json.loads(args.code.read_text(encoding="utf-8"))
    if not isinstance(description, dict):
        raise ValueError("Ожидается описание кода в формате JSON")
    generator = description.get("generator")
    validate_generator(generator)
    k = len(generator)
    n = len(generator[0])
    r = n - k
    check_bits(args.received, n, "Принятый вектор")
    if r > 16:
        raise ValueError("Для таблицы синдромов допустимо не более 16 проверочных строк")

    leaders = description.get("leaders")
    if (
        not isinstance(leaders, list)
        or len(leaders) != 1 << r
        or leaders[0] != 0
        or any(type(leader) is not int or not 0 <= leader < (1 << n) for leader in leaders)
    ):
        raise ValueError("В описании кода некорректная таблица синдромов")

    columns = syndrome_columns(parity_check_matrix(generator))
    value, error, corrected = decode(args.received, columns, leaders)
    if syndrome(error, columns) != value:
        raise ValueError("Выбранный лидер не соответствует синдрому")
    print(f"Синдром: {value:0{r}b}")
    print(f"Лидер: {error}")
    print(f"Исправленное слово: {corrected}")
    print(f"Сообщение: {corrected[:k]}")


def main() -> None:
    parser = argparse.ArgumentParser(description="ДЗ №2. Помехоустойчивое кодирование")
    commands = parser.add_subparsers(required=True)

    build_command = commands.add_parser("build", help="Построить таблицу синдромов")
    build_command.add_argument("generator", type=Path, help="Файл с матрицей G")
    build_command.add_argument("output", type=Path, help="Файл с описанием кода")
    build_command.set_defaults(run=run_build)

    encode_command = commands.add_parser("encode", help="Закодировать сообщение")
    encode_command.add_argument("generator", type=Path, help="Файл с матрицей G")
    encode_command.add_argument("message", help="Информационные биты")
    encode_command.add_argument("--error", help="Вектор ошибок")
    encode_command.set_defaults(run=run_encode)

    decode_command = commands.add_parser("decode", help="Декодировать по таблице синдромов")
    decode_command.add_argument("code", type=Path, help="Файл с описанием кода")
    decode_command.add_argument("received", help="Принятый вектор")
    decode_command.set_defaults(run=run_decode)

    args = parser.parse_args()
    try:
        args.run(args)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()
