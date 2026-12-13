# Начало сгенерированного фрагмента (OpenAI Codex).

import argparse
import sys
from fractions import Fraction
from pathlib import Path
from random import Random
from time import perf_counter

from channel import channel_capacity, parse_fraction, parse_probability, random_errors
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
    prange_bound,
    rate_results,
    simulate_linear,
)
from variant import DEFAULT_VARIANT


def generator_for_build(args: argparse.Namespace) -> list[str]:
    if args.generator is None:
        n = args.n if args.n is not None else DEFAULT_VARIANT.n
        k = args.k if args.k is not None else DEFAULT_VARIANT.k
        seed = args.seed if args.seed is not None else DEFAULT_VARIANT.seed
        return random_generator(n, k, seed)
    if args.n is not None or args.k is not None or args.seed is not None:
        raise ValueError("Укажите либо файл матрицы G, либо --n, --k и --seed")
    return read_generator(args.generator)


def run_build(args: argparse.Namespace) -> None:
    start = perf_counter()
    p = parse_probability(args.p) if args.p is not None else DEFAULT_VARIANT.p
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
    if args.error is not None or args.no_error:
        if args.seed is not None:
            raise ValueError("--seed применяется только для случайных ошибок")
        error = args.error if args.error is not None else "0" * n
        check_bits(error, n, "Вектор ошибок")
    else:
        p = parse_probability(args.p) if args.p is not None else DEFAULT_VARIANT.p
        seed = args.seed if args.seed is not None else DEFAULT_VARIANT.seed
        error = random_errors(n, p, Random(seed))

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


def run_rate(args: argparse.Namespace) -> None:
    start = perf_counter()
    p = parse_probability(args.p) if args.p is not None else DEFAULT_VARIANT.p
    epsilon = parse_fraction(args.epsilon, "epsilon") if args.epsilon is not None else DEFAULT_VARIANT.epsilon
    if not 0 < epsilon < 1:
        raise ValueError("epsilon должна быть строго между 0 и 1")
    results = rate_results(args.n, p, args.seed)

    print(f"n={args.n}, p={p}, epsilon={epsilon}, seed={args.seed}")
    print("k\tТочная вероятность ошибки\tПриближение")
    for k, probability in results:
        print(f"{k}\t{probability}\t{float(probability):.12g}")

    # k идут по убыванию, поэтому первое подходящее значение — наибольшее.
    best_k = next((k for k, probability in results if probability <= epsilon), None)
    if best_k is None:
        print("Среди проверенных кодов подходящий код не найден")
    else:
        rate = Fraction(best_k, args.n)
        capacity = channel_capacity(p)
        relation = "≤" if rate <= capacity else ">"
        print(f"Наибольшее подходящее k: {best_k}")
        print(f"Скорость R={best_k}/{args.n} ≈ {float(rate):.12g}")
        print(f"Пропускная способность c(p) ≈ {capacity:.12g}")
        print(f"Численное сравнение: R {relation} c(p)")
    print(f"Время подбора скорости: {perf_counter() - start:.3f} с", file=sys.stderr)


def run_simulation(args: argparse.Namespace) -> None:
    generator, leaders = read_code(args.code)
    count = args.simulate
    p = parse_probability(args.p) if args.p is not None else DEFAULT_VARIANT.p
    failures = simulate_linear(generator, leaders, count, p, args.seed)
    frequency = Fraction(failures, count)
    exact = error_probability(leader_spectrum(leaders, len(generator[0])), p)
    print(f"T={count}, p={p}, seed={args.seed}")
    print(f"Ошибки: {failures}/{count}")
    print(f"Частота ошибок: {float(frequency):.12g}")
    print(f"Точная вероятность: {exact} ≈ {float(exact):.12g}")
    print(f"Модуль отклонения: {float(abs(frequency - exact)):.12g}")


def run_prange(n: int, r: int, w: int) -> None:
    rows, iterations, bits, operations = prange_bound(n, r, w)
    print(f"Строк таблицы 2^r: {rows}")
    print(f"Нижняя оценка числа итераций A: {iterations}")
    print(f"Объём лидеров в битах: {bits}")
    print(f"Условный показатель A·r²·n: {operations}")


def add_linear_commands(commands) -> None:
    build_command = commands.add_parser("build", help="Построить таблицу синдромов")
    build_command.add_argument("generator", nargs="?", type=Path, help="Файл с матрицей G")
    build_command.add_argument("output", type=Path, help="Файл с описанием кода")
    build_command.add_argument("--n", type=int, help=f"Длина слова, по умолчанию {DEFAULT_VARIANT.n}")
    build_command.add_argument("--k", type=int, help=f"Длина сообщения, по умолчанию {DEFAULT_VARIANT.k}")
    build_command.add_argument("--seed", type=int, help=f"Зерно генератора, по умолчанию {DEFAULT_VARIANT.seed}")
    build_command.add_argument("--p", help=f"Вероятность переворота бита, по умолчанию {DEFAULT_VARIANT.p}")
    build_command.set_defaults(run=run_build)

    encode_command = commands.add_parser("encode", help="Закодировать сообщение")
    encode_command.add_argument("generator", nargs="?", type=Path, help="Файл с матрицей G")
    encode_command.add_argument("message", help="Информационные биты")
    encode_command.add_argument("--code", type=Path, help="Файл с описанием кода")
    error_source = encode_command.add_mutually_exclusive_group()
    error_source.add_argument("--error", help="Вектор ошибок")
    error_source.add_argument("--no-error", action="store_true", help="Передать без ошибок")
    error_source.add_argument("--p", help=f"Вероятность переворота бита, по умолчанию {DEFAULT_VARIANT.p}")
    encode_command.add_argument("--seed", type=int, help=f"Зерно генератора, по умолчанию {DEFAULT_VARIANT.seed}")
    encode_command.set_defaults(run=run_encode)

    decode_command = commands.add_parser("decode", help="Декодировать по таблице синдромов")
    decode_command.add_argument("code", type=Path, help="Файл с описанием кода")
    decode_command.add_argument("received", help="Принятый вектор")
    decode_command.set_defaults(run=run_decode)

    rate_command = commands.add_parser("rate", help="Подобрать скорость по порогу ошибки")
    rate_command.add_argument("--n", type=int, default=DEFAULT_VARIANT.n, help=f"Длина слова, по умолчанию {DEFAULT_VARIANT.n}")
    rate_command.add_argument("--p", help=f"Вероятность переворота бита, по умолчанию {DEFAULT_VARIANT.p}")
    rate_command.add_argument("--epsilon", help=f"Допустимая вероятность ошибки, по умолчанию {DEFAULT_VARIANT.epsilon}")
    rate_command.add_argument("--seed", type=int, default=DEFAULT_VARIANT.seed, help=f"Зерно генератора, по умолчанию {DEFAULT_VARIANT.seed}")
    rate_command.set_defaults(run=run_rate)

    simulation = commands.add_parser("simulate", help="Измерить частоту ошибок линейного кода")
    simulation.add_argument("code", type=Path, help="Файл с описанием кода")
    simulation.add_argument("--simulate", type=int, required=True, metavar="T")
    simulation.add_argument("--p", help=f"Вероятность переворота бита, по умолчанию {DEFAULT_VARIANT.p}")
    simulation.add_argument("--seed", type=int, default=DEFAULT_VARIANT.seed)
    simulation.set_defaults(run=run_simulation)

# Конец сгенерированного фрагмента (OpenAI Codex).
