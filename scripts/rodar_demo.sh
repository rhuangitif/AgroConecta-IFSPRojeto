#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_PATH="$HOME/.venvs/agroconecta-demo"

if [[ ! -f "$VENV_PATH/bin/activate" ]]; then
    echo "Ambiente virtual ausente: $VENV_PATH" >&2
    echo "Consulte o README para preparar o ambiente Linux da demonstracao." >&2
    exit 1
fi

cd "$PROJECT_ROOT"
source "$VENV_PATH/bin/activate"

if ! command -v gunicorn >/dev/null 2>&1; then
    echo "Gunicorn nao esta instalado no ambiente virtual ativo." >&2
    exit 1
fi

mkdir -p "$PROJECT_ROOT/logs"
python manage.py collectstatic --noinput
python manage.py migrate

printf '%s\n' \
    'Servidor em http://127.0.0.1:8000' \
    'Em outro terminal, inicie o tunel manualmente com:' \
    'cloudflared tunnel --url http://127.0.0.1:8000'

exec gunicorn setup.wsgi:application \
    --workers 3 \
    --bind 127.0.0.1:8000 \
    --access-logfile "$PROJECT_ROOT/logs/gunicorn-access.log" \
    --error-logfile "$PROJECT_ROOT/logs/gunicorn-error.log" \
    --capture-output
