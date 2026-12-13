import argparse

from linear_cli import add_linear_commands
from variant import print_variant


def main() -> None:
    parser = argparse.ArgumentParser(description="ДЗ №2. Помехоустойчивое кодирование")
    parser.add_argument("--variant", action="store_true", help="Показать параметры своего варианта")
    commands = parser.add_subparsers(dest="command")
    add_linear_commands(commands)

    args = parser.parse_args()
    if args.variant:
        if args.command is not None:
            parser.error("--variant запускается отдельно")
        print_variant()
        return
    if args.command is None:
        parser.error("укажите команду или --variant")

    try:
        args.run(args)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()
