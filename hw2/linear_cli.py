import argparse
import sys
from pathlib import Path
from random import Random
from time import perf_counter

from channel import parse_probability, random_errors
from linear import (
    build_syndrome_table,
    decode,
    encode,
    parity_check_matrix,
    random_generator,
    syndrome,
    syndrome_columns,
    xor_bits,
)
from linear_files import check_bits, read_code, read_generator, write_code
from linear_stats import (
    distance_bounds,
    error_probability,
    leader_spectrum,
    minimum_distance,
)


def generator_for_build(args: argparse.Namespace) -> list[str]:
    if args.generator is None:
        if args.n is None or args.k is None or args.seed is None:
            raise ValueError("Для генерации G укажите --n, --k и --seed")
        return random_generator(args.n, args.k, args.seed)
    if args.n is not None or args.k is not None or args.seed is not None:
        raise ValueError("Укажите либо файл матрицы G, либо --n, --k и --seed")
    return read_generator(args.generator)


def run_build(args: argparse.Namespace) -> None:
    start = perf_counter()
    p = parse_probability(args.p) if args.p is not None else None
    generator = generator_for_build(args)
    check = parity_check_matrix(generator)
    leaders = build_syndrome_table(check)
    n = len(generator[0])
    r = len(check)
    distance = minimum_distance(check)
    spectrum = leader_spectrum(leaders, n)
    hamming, singleton, existence = distance_bounds(n, r)
    write_code(args.output, generator, leaders)

    print("Проверочная матрица H")
    print("\n".join(check))
    print(f"Число синдромов: {len(leaders)}")
    print(f"Расстояние d: {distance}")
    print(f"Гарантированно исправляет ошибок: {(distance - 1) // 2}")
    print(f"Спектр лидеров по весам от 0 до {n}: {spectrum}")
    print(f"Проверка суммы спектра: {sum(spectrum)} = 2^{r} = {1 << r}")
    if p is not None:
        probability = error_probability(spectrum, p)
        print(f"Вероятность ошибки при p={p}: {probability} ≈ {float(probability):.12g}")
    print(f"Граница Хэмминга: d ≤ {hamming}")
    print(f"Граница Синглтона: d ≤ {singleton}")
    print(f"Граница Варшамова — Гильберта: существует код с d ≥ {existence}")
    print(f"Время построения: {perf_counter() - start:.3f} с", file=sys.stderr)


def run_encode(args: argparse.Namespace) -> None:
    if args.code is not None:
        if args.generator is not None:
            raise ValueError("Укажите либо файл матрицы G, либо --code")
        generator, _ = read_code(args.code)
    else:
        if args.generator is None:
            raise ValueError("Укажите файл матрицы G или --code")
        generator = read_generator(args.generator)

    n = len(generator[0])
    check_bits(args.message, len(generator), "Сообщение")
    if args.p is not None:
        if args.seed is None:
            raise ValueError("Для случайных ошибок нужны --p и --seed")
        error = random_errors(n, parse_probability(args.p), Random(args.seed))
    else:
        if args.seed is not None:
            raise ValueError("Для случайных ошибок нужны --p и --seed")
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
    build_command.add_argument("generator", nargs="?", type=Path, help="Файл с матрицей G")
    build_command.add_argument("output", type=Path, help="Файл с описанием кода")
    build_command.add_argument("--n", type=int, help="Длина кодового слова")
    build_command.add_argument("--k", type=int, help="Длина сообщения")
    build_command.add_argument("--seed", type=int, help="Зерно генератора матрицы")
    build_command.add_argument("--p", help="Вероятность переворота одного бита")
    build_command.set_defaults(run=run_build)

    encode_command = commands.add_parser("encode", help="Закодировать сообщение")
    encode_command.add_argument("generator", nargs="?", type=Path, help="Файл с матрицей G")
    encode_command.add_argument("message", help="Информационные биты")
    encode_command.add_argument("--code", type=Path, help="Файл с описанием кода")
    error_source = encode_command.add_mutually_exclusive_group()
    error_source.add_argument("--error", help="Вектор ошибок")
    error_source.add_argument("--p", help="Вероятность переворота одного бита")
    encode_command.add_argument("--seed", type=int, help="Зерно генератора ошибок")
    encode_command.set_defaults(run=run_encode)

    decode_command = commands.add_parser("decode", help="Декодировать по таблице синдромов")
    decode_command.add_argument("code", type=Path, help="Файл с описанием кода")
    decode_command.add_argument("received", help="Принятый вектор")
    decode_command.set_defaults(run=run_decode)
