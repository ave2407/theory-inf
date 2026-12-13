import argparse

from linear_cli import add_linear_commands


def main() -> None:
    parser = argparse.ArgumentParser(description="ДЗ №2. Помехоустойчивое кодирование")
    commands = parser.add_subparsers(required=True)
    add_linear_commands(commands)

    args = parser.parse_args()
    try:
        args.run(args)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()
