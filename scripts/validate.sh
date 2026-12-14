#!/usr/bin/env bash
set -euo pipefail
python -m compileall -q app src tests
pytest -q
bandit -r src -ll
pip-audit -r requirements.txt
gitleaks dir . --redact --no-banner --exit-code 1
