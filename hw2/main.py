# Начало сгенерированного фрагмента (OpenAI Codex).

import argparse

from bch_channel_cli import add_bch_channel_commands
from bch_cli import add_bch_commands
from linear_cli import add_linear_commands, run_prange
from variant import print_variant


def main() -> None:
    parser = argparse.ArgumentParser(description="ДЗ №2. Помехоустойчивое кодирование")
    standalone = parser.add_mutually_exclusive_group()
    standalone.add_argument("--variant", action="store_true", help="Показать параметры своего варианта")
    standalone.add_argument("--prange-bound", nargs=3, type=int, metavar=("N", "R", "W"), help="Оценка Пранжа")
    commands = parser.add_subparsers(dest="command")
    add_linear_commands(commands)
    add_bch_commands(commands)
    add_bch_channel_commands(commands)

    args = parser.parse_args()
    if args.variant:
        if args.command is not None:
            parser.error("--variant запускается отдельно")
        print_variant()
        return
    try:
        if args.prange_bound is not None:
            if args.command is not None:
                parser.error("--prange-bound запускается отдельно")
            run_prange(*args.prange_bound)
        elif args.command is None:
            parser.error("укажите команду, --variant или --prange-bound")
        else:
            args.run(args)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()

# Конец сгенерированного фрагмента (OpenAI Codex).
