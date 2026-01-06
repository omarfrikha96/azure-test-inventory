#!/usr/bin/env bash
set -e

# (optional but safe)
python manage.py collectstatic --noinput || true

gunicorn myproject.wsgi:application --bind 0.0.0.0:8000 --workers 2 --timeout 120