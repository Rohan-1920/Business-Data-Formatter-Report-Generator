#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

MODE="${1:-fast}"

case "$MODE" in
  fast)
    python -m pytest -m "not performance and not slow" -q
    ;;
  full)
    python -m pytest -v
    ;;
  coverage)
    python -m pytest -m "not performance and not slow" \
      --cov=src/business_data_formatter \
      --cov-report=term-missing \
      --cov-report=html
    ;;
  performance)
    python -m pytest -m performance -v
    ;;
  *)
    echo "Usage: $0 {fast|full|coverage|performance}"
    exit 1
    ;;
esac
