# Final Node 24 Actions rerun

- Tested commit: `0be6928d9492c593ec980026e849ec2b606c19dd`.
- GitHub Actions: https://github.com/muzili-05/clawhunt-22529-spring-cloud/actions/runs/52312507895
- Actual verification job 161786369412: success, 6m33s. GitHub check-run annotations: 0.
- The only implementation/config change from the previous independently verified version was the official workflow action runtime pins. Project frontend remains Node 22.14.0; the actions themselves use Node 24.
- Official actions pinned to exact upstream commits: checkout v5 fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09, setup-python v6 ece7cb06caefa5fff74198d8649806c4678c61a1, upload-artifact v6 b7c566a772e6b6bfb58ed0dc250532a479d7789f. Each action.yml was checked for runs.using=node24.

## Observed acceptance
The same complete Compose workflow actually ran again: both initial baseline suites passed and full suites rejected the incomplete starter; reference API and browser suites passed; all 4 deliberately defective variants were rejected for their specific intended behavior; the correct alternative passed both suites. The raw 65 artifact files below are copied byte-for-byte from this run.

- Exact run commands are in [.github/workflows/acceptance.yml](../../.github/workflows/acceptance.yml) and the command listing in [the prior run's evidence index](../compose-ci-review/README.md), which is identical for the Compose and verification steps.
- Environment/version: environment.log; builds: initial-compose.log and reference-compose.log; actual expected failures: initial-full-expected-failure.log and initial-full-ui-expected-failure.log; actual full reference outputs: reference-api.log and reference-ui.log.
- Raw negative variant outputs and verdicts: variants/desktop-only/, variants/fake-success/, variants/missing-confirmation/, variants/fake-refresh/. Correct alternate: variants/alternative/api.log and variants/alternative/ui.log. Screenshots and service/build logs remain alongside the test outputs.
- Earlier evidence directories remain historical records of the earlier run; this directory is the final re-verification. The succeeding evidence-only commit does not change the source, task, verifier, or workflow tested above.
