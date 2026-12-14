# Verification record

This record contains only checks actually executed in the preparation environment.

| Check | Result | Evidence |
|---|---|---|
| Python syntax compilation | PASS | `python -m compileall -q app src tests` |
| API tests | PASS | `python -m pytest -q` — 12 passed |
| Bandit | NOT RUN | Bandit is not installed in the environment and package-index access is unavailable |
| pip-audit | NOT RUN | pip-audit is not installed in the environment and package-index access is unavailable |
| Gitleaks | NOT RUN | Gitleaks and Docker are not installed in the environment |
| Kubernetes deployment | NOT RUN | Minikube and kubectl are not installed in the environment |

Run the missing checks in GitHub Actions or a machine with the listed tools installed. Do not present this record as evidence that the scanners or cluster deployment have passed.
