# Security review

## Scope

The project demonstrates three independent security classes required by Lab 7. The vulnerable demonstration revision is intentionally unsafe and must never be deployed. Its token is a fake test value, not a credential. The final revision removes it.

## Findings and remediation

| Class | Scanner / rule | Demonstration defect | Fix | Prevention |
|---|---|---|---|---|
| SAST: dynamic code execution | Bandit `B307` | `eval()` used on externally supplied text in `src/security_demo.py` | Removed dynamic evaluation; retain only SHA-256 fingerprinting | Run `bandit -r src -ll` on every change; prohibit dynamic evaluation of untrusted input |
| SCA: vulnerable dependency | pip-audit, advisory IDs reported by the tool for `requests==2.19.1` | Old Requests release pinned in the demonstration revision | Remove the obsolete pin; final requirements do not include Requests and use maintained pinned dependencies | Pin dependencies and run `pip-audit -r requirements.txt` in CI |
| Secrets: credential in source | Gitleaks default rules | Fake hard-coded token in the demonstration revision | Remove it; read `APP_API_TOKEN` from environment / Kubernetes Secret | Scan the working tree in CI; rotate credentials immediately after exposure; never bake secrets into images |

## Reproduction

The historical teaching commit is deliberately red. Check out the commit immediately after `demo: introduce security defects` and run:

```bash
bandit -r src -ll
pip-audit -r requirements.txt
docker run --rm -v "$PWD:/repo" zricethezav/gitleaks:latest dir /repo --redact --no-banner --exit-code 1
```

Each command is expected to return a non-zero exit status for its own finding. Return to `main` for the remediated state and run:

```bash
make security
pytest -q
```

The GitHub Actions workflow keeps the three checks in separate jobs. The job fails on any non-zero scanner result, so the complete workflow is red when a gate detects a finding. Do not copy fabricated scanner output into a report: attach the actual CI logs from the vulnerable and fixed revisions.

## Kubernetes secret handling

`APP_API_TOKEN` is injected with `secretRef` in `k8s/deployment.yaml`; non-sensitive settings are injected from `k8s/configmap.yaml`. The committed Secret manifest contains only a clearly marked placeholder for the lab. Replace it at deployment time with a generated value and keep the real value out of Git.
