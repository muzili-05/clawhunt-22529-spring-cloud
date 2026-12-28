## Final Node 24 Actions rerun

[Actual run 52312507895](compose-ci-node24/README.md) passed all acceptance stages with zero check-run annotations. Tested commit 0be6928d9492c593ec980026e849ec2b606c19dd. All 65 original artifact files are in compose-ci-node24/. Previous runs below are retained as history.

## Current complete verification after independent review

[Actual GitHub Actions run 52310318832](compose-ci-review/README.md) (tested SHA f6583b36eca4003bc55a09d8d55abf2648e962d7) passed initial/reference and all independent variants: four genuinely defective implementations rejected for specific behavioral reasons, and a different correct implementation passed both suites. The original 65 artifact files are under compose-ci-review/. The native and earlier CI evidence below is historical, not evidence for the revised verifier.

# Actual execution evidence — 2026-12-28
This evidence covers clean native builds and startup, actual HTTP requests through the Spring Cloud Gateway and browser interactions with the served Vue frontend. Environment and command lines are recorded. No output below is a predicted result.

| Check | Observed outcome | Evidence |
| --- | --- | --- |
| Both workspaces, Java17 Maven multi-module | BUILD SUCCESS | implementation/initial-maven-build.log, implementation/reference-maven-build.log |
| Both frontend TypeScript/Vite production builds | PASS | implementation/initial-frontend-build.log, implementation/reference-frontend-build.log |
| Initial desktop/catalog regression | PASS | initial/api-baseline.log, initial/ui-baseline.log, initial/initial-desktop.png |
| Intentionally incomplete initial full booking acceptance | FAIL as required; real HTTP 501 | initial/full-expected-fail.log |
| Reference API: catalog, persistence, invalid input, race | all requested checks PASS | reference/api.log |
| Reference UI: desktop/mobile, shared state, 409, network retry | all requested checks PASS | reference/ui.log, reference/desktop-booked.png, reference/mobile-booked.png, reference/mobile-conflict.png |
| Defective variant: desktop-only, hides mobile booking | FAIL as required; booking control hidden | variants/desktop-only/ui-expected-failure.log |
| Defective variant: fake success with no actual POST | FAIL as required; expected response never occurs | variants/fake-success/ui-expected-failure.log |
| Alternate correct implementation: linear-scan availability, changed copy | full API + UI suites PASS | variants/alternative/api.log, variants/alternative/ui.log |
| Native runner safety (port validation and loopback binding) | post-patch runtime smoke and port preflight | implementation/hardened-port-preflight.log, implementation/hardened-reference-smoke.log, implementation/hardened-initial-smoke.log |
| Docker Compose (GitHub Actions) | PASS for both initial baseline/expected rejection and complete reference | compose-ci/README.md, compose-ci/reference-api.log, compose-ci/reference-ui.log |

`environment.log` and `implementation/environment.txt` record actual versions and build commands. Per-workspace startup/service logs show actual processes. The dependency manifest is `implementation/resolved-dependency-manifest.json`. Each negative test is run independently after fresh startup, and a nonzero exit is an expected result only for that identified deliberately defective variant.

The actual browser screenshots are captured by the verifier after real requests, not composited mockups. The public package may redact only executor-specific absolute working-directory prefixes in logs (replaced with `<workspace>` or `<variant workspace>`), leaving command arguments, test outputs, errors, timestamps and pass/fail results intact. Original unredacted logs are retained in the private working area. The successful GitHub Actions run actually built and exercised both workspaces using Docker Compose; see the separate Compose evidence below.

## Docker Compose acceptance

See [actual successful CI run, public original logs and screenshots](compose-ci/README.md). The native checks above remain independently recorded.
