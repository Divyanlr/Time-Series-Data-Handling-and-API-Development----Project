#!/usr/bin/env bash
set -e
export PYTHONUNBUFFERED=1
exec uvicorn app:app --host ${APP_HOST:-0.0.0.0} --port ${APP_PORT:-8000}
