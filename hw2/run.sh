#!/bin/sh
# Начало сгенерированного фрагмента (OpenAI Codex).

set -eu

project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 -B "$project_dir/main.py" "$@"

# Конец сгенерированного фрагмента (OpenAI Codex).
