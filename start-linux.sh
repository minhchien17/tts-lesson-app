#!/bin/bash
# Start Lesson Voices on Linux:  ./start-linux.sh
cd "$(dirname "$0")" || exit 1
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null 2>&1; then
    echo "Installing the uv helper (first time only)..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi
exec uv run --quiet --no-dev --python 3.12 app.py "$@"
