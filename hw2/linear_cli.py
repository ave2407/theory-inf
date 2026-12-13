import argparse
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
from linear_files import check_bits, read_code, read_generator, write_code


def run_build(args: argparse.Namespace) -> None:
    generator = read_generator(args.generator)
    check = parity_check_matrix(generator)
    leaders = build_syndrome_table(check)
    write_code(args.output, generator, leaders)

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
    generator, leaders = read_code(args.code)
    k = len(generator)
    n = len(generator[0])
    r = n - k
    check_bits(args.received, n, "Принятый вектор")
    columns = syndrome_columns(parity_check_matrix(generator))
    value, error, corrected = decode(args.received, columns, leaders)
    if syndrome(error, columns) != value:
        raise ValueError("Выбранный лидер не соответствует синдрому")
    print(f"Синдром: {value:0{r}b}")
    print(f"Лидер: {error}")
    print(f"Исправленное слово: {corrected}")
    print(f"Сообщение: {corrected[:k]}")


def add_linear_commands(commands) -> None:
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
