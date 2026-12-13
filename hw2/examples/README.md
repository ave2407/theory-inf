# Примеры для задач 2.1–2.3

## 2.1. Линейный код

- `repetition_g.txt` — матрица кода повторения `[3, 1]`.
- `linear_6_3_g.txt` — матрица кода `[6, 3]`. На входе три бита, на выходе шесть.
- `linear_6_3_code.json` — готовое описание этого кода. В `generator` лежат строки матрицы G. В `leaders` индекс — синдром, записанный числом, а значение — маска предполагаемой ошибки, тоже записанная числом.
- `invalid_g.txt` — матрица, у которой первые три столбца не образуют единичную матрицу.

Команды запускаются из корня репозитория. Готовые примеры лежат в `hw2/examples/`. Новые файлы программа записывает в `hw2/output/`, этот каталог игнорируется Git.

```bash
mkdir -p hw2/output
python3 hw2/main.py build hw2/examples/linear_6_3_g.txt hw2/output/linear_6_3_code.json --p 1/10
python3 hw2/main.py encode --code hw2/output/linear_6_3_code.json 101 --error 010000
python3 hw2/main.py decode hw2/output/linear_6_3_code.json 111101
```

Для кода `[6, 3]` расстояние равно 3 и гарантированно исправляется одна ошибка. Сообщение `101` кодируется в `101101`. Маска `010000` меняет второй бит, поэтому принимаем `111101`. Декодер получает синдром `101`, берёт лидера `010000` и восстанавливает сообщение `101`.

По умолчанию `encode` генерирует случайную маску по `p` и `seed` варианта.
Эти значения можно переопределить флагами `--p` и `--seed`.
Для передачи без ошибок есть флаг `--no-error`.

```bash
python3 hw2/main.py encode --code hw2/examples/linear_6_3_code.json 101 --p 1/10 --seed 2
```

Проверка ошибочного входа должна завершиться сообщением о первых трёх столбцах и кодом возврата 2.

```bash
python3 hw2/main.py build hw2/examples/invalid_g.txt hw2/output/invalid.json
```

## Свой вариант

Номер в списке задаётся в `hw2/variant.py`. Класс `Variant` вычисляет параметры,
`--variant` их показывает. Для генерации матрицы `build` берёт из варианта
пропущенные `n`, `k`, `p` и `seed`. При чтении матрицы из файла её размеры
задают `n` и `k`. Любое явно заданное допустимое значение имеет приоритет.
По умолчанию `seed` равен номеру студента.

```bash
mkdir -p hw2/output
python3 hw2/main.py --variant
python3 hw2/main.py build hw2/output/variant2_code.json
```

## Подбор скорости

```bash
python3 hw2/main.py rate
python3 hw2/main.py rate --epsilon 1/10
```

Команда фиксирует `n` и для каждого `k` строит один код с тем же `seed`.
Для варианта 2 при пороге `1/10000` среди проверенных кодов подходящего нет.
При пороге `1/10` подходит `k=19`, вероятность ошибки около `0.07182`.

### Симуляция и оценка Пранжа

```bash
sh hw2/run.sh simulate hw2/examples/linear_6_3_code.json --simulate 1000 --p 1/10
sh hw2/run.sh --prange-bound 10 4 2
```

## 2.2. Поле и код БЧХ

`field4.json` содержит описание поля с многочленом `x^4 + x + 1`.
`invalid_field_config.json` задаёт неприводимый многочлен степени 4 с
непримитивным корнем. Для поля и кодов целые числа `primitive` и `g`
хранят коэффициент при `x^i` в бите `i`.

```bash
sh hw2/run.sh field --m 4 --table --output hw2/output/field4.json
sh hw2/run.sh field-calc a^3 0100 --field hw2/examples/field4.json
sh hw2/run.sh field --m 4 --config hw2/examples/invalid_field_config.json
sh hw2/run.sh bch-build hw2/output/bch15.json --m 4 --t 2 --spectrum
sh hw2/run.sh bch-encode hw2/examples/bch15_code.json 1010010
```

Векторы поля и БЧХ печатаются в порядке коэффициентов `1, x, x^2, …`.
Например, элемент поля `0100` соответствует α, его можно задать как `a^1`.
`bch15_code.json` и `bch31_code.json` — готовые описания кодов `[15, 7]`
и `[31, 21]`.

## 2.3. Передача текста

```bash
sh hw2/run.sh bch-send hw2/examples/bch15_code.json hw2/examples/text_utf8.txt hw2/output/received.json --p 1/100 --seed 2
sh hw2/run.sh bch-decode hw2/examples/bch15_code.json hw2/output/received.json hw2/output/restored.txt
cmp hw2/examples/text_utf8.txt hw2/output/restored.txt
sh hw2/run.sh bch-decode hw2/examples/bch15_code.json --syndrome hw2/examples/bch15_syndromes.txt
sh hw2/run.sh bch-lfsr --field hw2/examples/field4.json --lfsr hw2/examples/lfsr_sequence.txt
sh hw2/run.sh bch-simulate hw2/examples/bch31_code.json --simulate 10000
```

- `bch_received15.json` — готовый результат той же передачи. В JSON только
  длина текста в байтах `byte_count` и массив строк `received`.
- `bch15_syndromes.txt` — четыре элемента поля через пробел. Декодер должен
  найти позиции 1 и 10 при нумерации с нуля. `bch15_zero_syndromes.txt`
  проверяет случай без ошибок.
- `lfsr_sequence.txt` — шесть элементов поля через пробел. Кратчайшая длина
  регистра равна 2.
- `empty_utf8.txt` проверяет нулевую длину файла и отсутствие блоков.

Внутри байта текста первым идёт старший бит. Первый бит каждого блока
становится коэффициентом при `x^0`. После декодирования программа сохраняет
восстановленные байты и проверяет, образуют ли они корректный UTF‑8.
