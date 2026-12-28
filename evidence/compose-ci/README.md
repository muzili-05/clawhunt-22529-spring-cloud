# Actual Docker Compose acceptance run

- Tested source commit: `91d876aeaf131c72bfe2159c8707b546380a1b12`.
- Public GitHub Actions run: https://github.com/muzili-05/clawhunt-22529-spring-cloud/actions/runs/52303332325
- Conclusion: success (verify job 161755388433, 2m41s).
- Environment: Ubuntu Linux x86_64, Docker Engine 29.4.2, Docker Compose v5.1.3, Python 3.12.16 and Playwright 1.62.0. See environment.log, build logs and service logs for actual versions.
- The logs and PNGs in this directory are the original downloaded CI artifact bytes. Empty initial cleanup/health logs reflect that the workflow already stopped the starter after its baseline tests.

## Commands recorded by the workflow

```bash
docker compose -p lab-initial -f initial/compose.yaml up --build --wait
python verifier/verify_api.py --baseline-only
python verifier/verify_ui.py --baseline-only --evidence ci-evidence/initial
python verifier/verify_api.py
docker compose -p lab-initial -f initial/compose.yaml down
docker compose -p lab-reference -f reference/compose.yaml up --build --wait
python verifier/verify_api.py
python verifier/verify_ui.py --evidence ci-evidence/reference
docker compose -p lab-reference -f reference/compose.yaml down
```

The full starter verifier deliberately returns nonzero because booking is unimplemented (HTTP 501). The workflow checks that expected failure; the reference API and browser verifier both pass. See initial-full-expected-failure.log, reference-api.log, and reference-ui.log for the exact outputs. The native negative/alternative implementation evidence is in ../variants/; it is separate from the Compose run.

The preceding CI run (52302803241) built the containers but failed the web health probe; commit 91d876a fixes it and preserves failure diagnostics. This subsequent evidence-only commit does not alter the tested application or verifier sources.
