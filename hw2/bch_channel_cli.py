# Начало сгенерированного фрагмента (OpenAI Codex).

import argparse
import json
import sys
from math import sqrt
from pathlib import Path
from time import perf_counter

from bch import read_bch
from bch_channel import read_received, receive_text, send_text, simulate_bch, tail_probability
from bch_cli import read_field
from bch_decoder import BCHDecoder
from channel import parse_probability
from field import Field
from lfsr import connection_attempts
from variant import DEFAULT_VARIANT


def field_polynomial(field: Field, coefficients: list[int], variable: str) -> str:
    """Печатает многочлен над полем, показывая ненулевые коэффициенты степенями α."""
    terms = []
    for degree, value in reversed(list(enumerate(coefficients))):
        if value == 0:
            continue
        coefficient = "1" if value == 1 else f"α^{field.logs[value]}"
        if degree:
            power = variable if degree == 1 else f"{variable}^{degree}"
            terms.append(power if value == 1 else f"({coefficient}){power}")
        else:
            terms.append(coefficient)
    return " + ".join(terms) or "0"


def run_send(args: argparse.Namespace) -> None:
    code = read_bch(args.code)
    data = args.text.read_bytes()
    p = parse_probability(args.p) if args.p is not None else DEFAULT_VARIANT.p
    try:
        received = send_text(code, data, p, args.seed)
    except UnicodeDecodeError as exc:
        raise ValueError("Исходный файл должен содержать текст в UTF-8") from exc
    content = {"byte_count": len(data), "received": received}
    args.output.write_text(json.dumps(content) + "\n", encoding="utf-8")
    print(f"Байтов в тексте: {len(data)}, блоков: {len(received)}")


def run_syndrome(decoder: BCHDecoder, path: Path) -> None:
    field = decoder.code.field
    tokens = path.read_text(encoding="utf-8").split()
    if len(tokens) != 2 * decoder.code.t:
        raise ValueError(f"Требуется {2 * decoder.code.t} синдромов")
    values = [field.element(token) for token in tokens]
    locator, reason = decoder.locate(values)
    if locator is None:
        print(f"Отказ: {reason}")
    elif decoder.syndromes(locator.mask) != values:
        print("Отказ: синдромы найденной маски не совпадают со входными")
    else:
        print(f"L={len(locator.connection) - 1}")
        print(f"C(z) = {field_polynomial(field, locator.connection, 'z')}")
        print(f"Λ(X) = {field_polynomial(field, locator.connection[::-1], 'X')}")
        print(f"Позиции ошибок: {locator.positions}")


def run_bch_decode(args: argparse.Namespace) -> None:
    code = read_bch(args.code)
    if args.syndrome is not None:
        if args.received is not None or args.output is not None:
            raise ValueError("Для --syndrome передайте код и файл синдромов")
        run_syndrome(BCHDecoder(code), args.syndrome)
        return
    if args.received is None or args.output is None:
        raise ValueError("Для декодирования нужны файл принятых блоков и путь результата")
    byte_count, received = read_received(args.received, code)
    restored = receive_text(code, received, byte_count)
    args.output.write_bytes(restored)
    try:
        text = restored.decode("utf-8")
    except UnicodeDecodeError:
        print("Результат содержит некорректный UTF-8. Исходные байты результата записаны в файл.")
    else:
        print("Восстановленный текст:")
        print(text)


def run_lfsr(args: argparse.Namespace) -> None:
    field = read_field(args.field)
    sequence = [field.element(item) for item in args.lfsr.read_text(encoding="utf-8").split()]
    for length, result in connection_attempts(field, sequence, len(sequence)):
        if result is None:
            print(f"L={length}: система несовместна")
            continue
        coefficients, nonunique = result
        print(f"L={length}: система совместна")
        print(f"C(z) = {field_polynomial(field, [1] + coefficients, 'z')}")
        if nonunique:
            print("Решение не единственно, свободные переменные равны нулю")


def run_bch_simulation(args: argparse.Namespace) -> None:
    start = perf_counter()
    code = read_bch(args.code)
    count = args.simulate
    p = parse_probability(args.p) if args.p is not None else DEFAULT_VARIANT.p
    success, refusals, incorrect, mismatches, other_failures = simulate_bch(code, count, p, args.seed)
    exact = tail_probability(code.n, code.t, p)
    exact_float = float(exact)
    print(f"N={code.n}, K={code.k}, t={code.t}, B={count}, p={p}, seed={args.seed}")
    print(f"Успех: {success}/{count} = {success / count:.12g}")
    for label, amount in (("Отказ", refusals), ("Ложное исправление", incorrect)):
        frequency = amount / count
        print(f"{label}: {amount}/{count} = {frequency:.12g}, SE={sqrt(frequency * (1 - frequency) / count):.12g}")
    print(f"Неуспех БЧХ: {refusals + incorrect}/{count} = {(refusals + incorrect) / count:.12g}")
    print(f"Точная Pr[wt(e) > t]: {exact} ≈ {exact_float:.12g}, SE={sqrt(exact_float * (1 - exact_float) / count):.12g}")
    print(f"Поблочная сверка неуспеха с wt(e) > t: расхождений {mismatches}")
    if other_failures is not None:
        print(f"Ошибки таблицы синдромов: {other_failures}/{count} = {other_failures / count:.12g}")
    print(f"Время симуляции БЧХ: {perf_counter() - start:.3f} с", file=sys.stderr)


def add_bch_channel_commands(commands) -> None:
    send = commands.add_parser("bch-send", help="Передать UTF-8-текст через канал")
    send.add_argument("code", type=Path)
    send.add_argument("text", type=Path)
    send.add_argument("output", type=Path)
    send.add_argument("--p", help=f"Вероятность переворота бита, по умолчанию {DEFAULT_VARIANT.p}")
    send.add_argument("--seed", type=int, default=DEFAULT_VARIANT.seed)
    send.set_defaults(run=run_send)

    decode = commands.add_parser("bch-decode", help="Декодировать блоки БЧХ или заданные синдромы")
    decode.add_argument("code", type=Path)
    decode.add_argument("received", nargs="?", type=Path)
    decode.add_argument("output", nargs="?", type=Path)
    decode.add_argument("--syndrome", type=Path, help="Файл с 2t элементами поля через пробел")
    decode.set_defaults(run=run_bch_decode)

    lfsr = commands.add_parser("bch-lfsr", help="Найти кратчайший регистр сдвига")
    lfsr.add_argument("--field", type=Path, required=True, help="Сохранённое описание поля")
    lfsr.add_argument("--lfsr", type=Path, required=True, help="Элементы последовательности через пробел")
    lfsr.set_defaults(run=run_lfsr)

    simulation = commands.add_parser("bch-simulate", help="Измерить частоты исходов БЧХ")
    simulation.add_argument("code", type=Path)
    simulation.add_argument("--simulate", type=int, required=True, metavar="B")
    simulation.add_argument("--p", help=f"Вероятность переворота бита, по умолчанию {DEFAULT_VARIANT.p}")
    simulation.add_argument("--seed", type=int, default=DEFAULT_VARIANT.seed)
    simulation.set_defaults(run=run_bch_simulation)

# Конец сгенерированного фрагмента (OpenAI Codex).
