#!/bin/bash
# Runs the tests of played scores in parallel: lilypond/test.sh [TEST FILES OR PYTEST OPTIONS…]
set -euo pipefail
cd "$(dirname "$0")"
[[ "$*" == *tests/* ]] || set -- tests "$@"
uv run -q --no-project --with pytest==9.0.2 --with pytest-xdist==3.8.0 --with playwright==1.57.0 \
  --with-requirements play.py pytest -q -n "${JOBS:-6}" "$@"
