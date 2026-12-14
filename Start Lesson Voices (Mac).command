#!/bin/bash
# Double-click this file to start Lesson Voices on a Mac.
cd "$(dirname "$0")" || exit 1
clear
echo ""
echo "  ============================================="
echo "     Lesson Voices  -  starting, please wait..."
echo "  ============================================="
echo ""

# 1. Get "uv", a small helper that installs Python for us (first time only)
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null 2>&1; then
    echo "  First time setup: installing the helper. This takes about a minute."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi
if ! command -v uv >/dev/null 2>&1; then
    echo ""
    echo "  Sorry, the setup could not finish. Please check your internet"
    echo "  connection and double-click this file again."
    read -r -p "  Press Enter to close."
    exit 1
fi

# 2. Start the app. The first start also downloads what it needs.
echo "  Getting everything ready. The first start can take a few minutes..."
echo ""
if ! uv run --quiet --no-dev --python 3.12 app.py; then
    echo ""
    echo "  Something went wrong. Take a screenshot of this window and send it"
    echo "  to the person who shared the app with you."
    read -r -p "  Press Enter to close."
fi
