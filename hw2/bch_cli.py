# Начало сгенерированного фрагмента (OpenAI Codex).

import argparse
import json
from pathlib import Path

from bch import build_bch, read_bch, spectrum, write_bch
from binary_poly import polynomial_text, read_vector, remainder, vector
from field import POLYNOMIALS, Field, field_from_config, field_from_description
from variant import DEFAULT_VARIANT


def read_field(path: Path) -> Field:
    return field_from_description(json.loads(path.read_text(encoding="utf-8")))


def field_from_args(args: argparse.Namespace) -> Field:
    if args.field is not None:
        if args.m is not None or args.config is not None:
            raise ValueError("Укажите либо --field, либо параметры --m и --config")
        return read_field(args.field)
    m = args.m if args.m is not None else DEFAULT_VARIANT.m
    return field_from_config(m, args.config or POLYNOMIALS)


def run_field(args: argparse.Namespace) -> None:
    field = field_from_args(args)
    print(f"Поле F_{field.size}: {polynomial_text(field.primitive)}")
    print(f"Порядок α: {field.n}")
    if args.table:
        for value in field.powers:
            print(field.describe(value))
    if args.output is not None:
        data = {"m": field.m, "primitive": field.primitive}
        args.output.write_text(json.dumps(data) + "\n", encoding="utf-8")


def run_field_calc(args: argparse.Namespace) -> None:
    field = field_from_args(args)
    beta = field.element(args.beta)
    gamma = field.element(args.gamma)
    print(f"β + γ: {field.describe(beta ^ gamma)}")
    print(f"β · γ: {field.describe(field.mul(beta, gamma))}")
    quotient = field.describe(field.div(beta, gamma)) if gamma else "деление на нуль невозможно"
    print(f"β / γ: {quotient}")
    print(f"√β: {field.describe(field.sqrt(beta))}")
    order = field.order(beta) if beta else "не определён для нуля"
    print(f"Порядок β: {order}")


def run_bch_build(args: argparse.Namespace) -> None:
    code, entries = build_bch(field_from_args(args), args.t)
    counts = spectrum(code) if args.spectrum else None
    for j, exponents, poly, first in entries:
        note = "" if first is None else f" (совпадает с j={first})"
        print(f"j={j}, класс={exponents}, минимальный многочлен: {polynomial_text(poly)}{note}")
    print(f"N={code.n}, K={code.k}, t={code.t}, δ={2 * code.t + 1}")
    print(f"g(x) = {polynomial_text(code.g)}")
    if counts is not None:
        distance = next(weight for weight, count in enumerate(counts) if weight > 0 and count)
        print(f"Весовой спектр от 0 до {code.n}: {counts}")
        print(f"Истинное расстояние d={distance}, конструктивное δ={2 * code.t + 1}")
    write_bch(args.output, code)


def run_bch_encode(args: argparse.Namespace) -> None:
    code = read_bch(args.code)
    message = read_vector(args.message, code.k, "Сообщение")
    word = code.encode(message)
    residue = remainder(word, code.g)
    if residue:
        raise ValueError("Кодовое слово должно делиться на g")
    print(f"Кодовое слово: {vector(word, code.n)}")
    print(f"Остаток от деления на g: {residue}")


def add_field_input(command) -> None:
    command.add_argument("--m", type=int, help=f"Степень поля, по умолчанию {DEFAULT_VARIANT.m}")
    command.add_argument("--config", type=Path, help="Конфигурация примитивных многочленов")
    command.add_argument("--field", type=Path, help="Сохранённое описание поля")


def add_bch_commands(commands) -> None:
    field = commands.add_parser("field", help="Построить поле F_(2^m)")
    add_field_input(field)
    field.add_argument("--table", action="store_true", help="Показать степени α")
    field.add_argument("--output", type=Path, help="Записать описание поля")
    field.set_defaults(run=run_field)

    calc = commands.add_parser("field-calc", help="Операции с двумя элементами поля")
    add_field_input(calc)
    calc.add_argument("beta", help="Первый элемент поля")
    calc.add_argument("gamma", help="Второй элемент поля")
    calc.set_defaults(run=run_field_calc)

    build = commands.add_parser("bch-build", help="Построить код БЧХ")
    add_field_input(build)
    build.add_argument("output", type=Path, help="Куда записать описание кода")
    build.add_argument("--t", type=int, default=DEFAULT_VARIANT.t, help="Число исправляемых ошибок")
    build.add_argument("--spectrum", action="store_true", help="Посчитать весовой спектр при K ≤ 21")
    build.set_defaults(run=run_bch_build)

    encode = commands.add_parser("bch-encode", help="Закодировать один блок БЧХ")
    encode.add_argument("code", type=Path, help="Файл с описанием кода")
    encode.add_argument("message", help="Информационные биты от младшего коэффициента")
    encode.set_defaults(run=run_bch_encode)

# Конец сгенерированного фрагмента (OpenAI Codex).
