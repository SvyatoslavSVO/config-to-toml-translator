#!/usr/bin/env sh
set -e

PYTHON_BIN=".venv/bin/python"
if [ ! -x "$PYTHON_BIN" ]; then
    PYTHON_BIN="python3"
fi

if [ "$1" = "test" ]; then
    "$PYTHON_BIN" -m pytest
    exit $?
fi

"$PYTHON_BIN" -m src.cli "$@"
