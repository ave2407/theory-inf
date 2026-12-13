# ДЗ №2. Помехоустойчивое кодирование

Вариант 2. Python 3.11+ и стандартная библиотека.

```bash
mkdir -p hw2/output
sh hw2/run.sh --variant
sh hw2/run.sh --help
sh hw2/run.sh build hw2/output/linear.json
sh hw2/run.sh simulate hw2/output/linear.json --simulate 1000
sh hw2/run.sh bch-build hw2/output/bch.json
sh hw2/run.sh bch-send hw2/output/bch.json hw2/examples/text_utf8.txt hw2/output/received.json
sh hw2/run.sh bch-decode hw2/output/bch.json hw2/output/received.json hw2/output/restored.txt
```

Формулы варианта и значения по умолчанию находятся в `variant.py`. Параметры
команд можно переопределять флагами. Для выходных файлов используется
`hw2/output/`, игнорируемый Git.

- [Примеры всех режимов и форматы файлов](examples/README.md)
- [Отчёт с проектными решениями и замерами](REPORT.md)
- [Вывод программы](RESULTS.md)
- [Источники и использование генерации кода](SOURCES.md)

Проверки из корня репозитория:

```bash
PYTHONPATH=hw2 python3 -B -m unittest discover -s hw2/tests -v
```
