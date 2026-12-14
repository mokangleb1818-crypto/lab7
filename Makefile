.PHONY: install test sast sca secrets security run

install:
	python3 -m pip install -r requirements.txt

test:
	pytest -q

sast:
	bandit -r src -ll

sca:
	pip-audit -r requirements.txt

secrets:
	gitleaks dir . --redact --no-banner --exit-code 1

security: sast sca secrets

run:
	uvicorn app.main:app --reload
