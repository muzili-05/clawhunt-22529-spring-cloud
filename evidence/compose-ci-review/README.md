# Actual complete Docker Compose verification after independent review

- Tested source commit: `f6583b36eca4003bc55a09d8d55abf2648e962d7`.
- Public run: https://github.com/muzili-05/clawhunt-22529-spring-cloud/actions/runs/52310318832
- Verify job ID: 161779013569. Actual outcome: success, 6m16s.
- 65 original artifact files (logs and PNGs), copied byte-for-byte from that run. The subsequent evidence-only commit does not modify the tested source, verifier, or CI workflow.
- Environment: Ubuntu Linux x86_64, Docker Engine 29.4.2, Docker Compose 5.1.3, Python 3.12.16, Playwright 1.62.0; see environment.log. Java, frontend and dependency details are in the actual compose/build/service logs. GitHub's runner emitted a Node 20-action deprecation warning, not a job failure.

## Observed acceptance outcomes

| Scope | Actual outcome | Evidence |
| --- | --- | --- |
| Initial API and desktop baseline | Pass | initial-api-baseline.log, initial-ui-baseline.log, initial/desktop-baseline.png |
| Initial full API | Correctly rejects unimplemented reservation: HTTP 501 with message | initial-full-expected-failure.log |
| Initial full UI | Correctly rejects mobile horizontal overflow | initial-full-ui-expected-failure.log |
| Reference API | Pass: booking, date/input bounds, conflict, 4 x 4 synchronized clients with one success per round | reference-api.log |
| Reference browser | Pass: desktop regression, mobile+desktop booking, visible confirmation/list, real 409 refresh of two remote slots, retained input and retry after network failure, invalid date | reference-ui.log, reference/ |
| Desktop-only variant | Correctly rejected; desktop baseline passed, mobile booking control hidden | variants/desktop-only/ui-expected-failure.log, verdict.log in that directory |
| Fake-success variant | Correctly rejected; builds/starts, but no actual POST response | variants/fake-success/ui-expected-failure.log, verdict.log in that directory |
| Missing-confirmation variant | Correctly rejected; actual booking occurs but success feedback not visible | variants/missing-confirmation/ui-expected-failure.log, verdict.log in that directory |
| Fake-refresh variant | Correctly rejected; observed actual 409, no real refresh afterwards | variants/fake-refresh/ui-expected-failure.log, verdict.log in that directory |
| Alternative correct variant | Both complete suites pass after different availability algorithm and display text | variants/alternative/api.log, ui.log in that directory |

Build and service logs reside next to each test log. The exact independent workflow is in `.github/workflows/acceptance.yml`.

## Reproduction commands used in CI

```bash
python -m pip install -r verifier/requirements.txt
python -m playwright install --with-deps chromium
docker compose -p lab-initial -f initial/compose.yaml up --build --wait
python verifier/verify_api.py --baseline-only
python verifier/verify_ui.py --baseline-only --evidence ci-evidence/initial
python verifier/verify_api.py
python verifier/verify_ui.py --evidence ci-evidence/initial-full
docker compose -p lab-initial -f initial/compose.yaml down
docker compose -p lab-reference -f reference/compose.yaml up --build --wait
python verifier/verify_api.py
python verifier/verify_ui.py --evidence ci-evidence/reference
docker compose -p lab-reference -f reference/compose.yaml down
for kind in desktop-only fake-success missing-confirmation fake-refresh alternative; do
  workspace="$RUNNER_TEMP/lab-$kind"
  evidence="$GITHUB_WORKSPACE/ci-evidence/variants/$kind"
  python verifier/make_variant.py "$kind" --out "$workspace"
  docker compose -p "lab-$kind" -f "$workspace/compose.yaml" up --build --wait
  # Alternative: both suites must pass. Negative variants: UI must reject for the specific reason.
  if [ "$kind" = alternative ]; then python verifier/verify_api.py; fi
  python verifier/verify_ui.py --evidence "$evidence"
  docker compose -p "lab-$kind" -f "$workspace/compose.yaml" down
done
```

The actual CI handles expected nonzero exits explicitly and validates their intended failure messages; it always cleans up isolated services. These commands reproduce the test flow, not a claim that all individual deliberately negative test processes exit zero. See original logs for the actual outputs.

Earlier evidence in ../compose-ci and ../variants remains historical proof for the corresponding earlier versions. This directory is the current complete verification.
