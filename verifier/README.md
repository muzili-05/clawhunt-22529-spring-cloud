# Independent black-box acceptance
The verifier is deliberately outside both application trees and does not import implementation code or inspect database internals. Its stable interfaces are the public HTTP JSON contract and named, user-facing controls. It tests actual server behavior and the real browser. Source-level changes are allowed; don't alter the verifier to game the checks.

Requirements: Python 3.10+ (API suite needs only stdlib), `pip install playwright` and `python -m playwright install chromium` for UI, or a supported Chromium executable via `--chromium`. Run on a clean isolated database with fixture dates available as documented. Do not execute against production.

After starting initial or reference with gateway and frontend listening, run:
```sh
python verifier/verify_api.py --base http://127.0.0.1:8080 --baseline-only
python verifier/verify_ui.py --base http://127.0.0.1:8080 --ui http://127.0.0.1:5173 --baseline-only --evidence evidence/initial
```
For reference on a fresh fixture, omit `--baseline-only`. Full browser acceptance includes desktop baseline, actual mobile and desktop bookings, visible board/list/confirmation, two independently changed slots after a real conflict refresh, network failure retry, invalid date, and horizontal control geometry. The API full suite occupies dates 12, 14–16, 20–21 May 2030; browser suite uses 17–19, so they can run consecutively on the same freshly started instance. Multiple synchronized race rounds are correctness tests, not throughput/load benchmarks. Each requires clean slots for its test dates. Reset the isolated app for any re-run. A nonzero process exit is a failed acceptance. The initial full test is intentionally expected to fail. Preserve stdout/stderr and screenshots and explain that deliberately defective variants should fail.

## Verifier sensitivity and alternate implementation
`make_variant.py` creates a new, isolated variant tree from reference without changing reference:
```sh
python verifier/make_variant.py desktop-only --out /tmp/lab-negative-desktop
python verifier/make_variant.py fake-success --out /tmp/lab-negative-fake
python verifier/make_variant.py missing-confirmation --out /tmp/lab-negative-confirmation
python verifier/make_variant.py fake-refresh --out /tmp/lab-negative-refresh
python verifier/make_variant.py alternative --out /tmp/lab-alternative
```
Build and start each new workspace with fresh data, then run verifier. The desktop-only variant hides mobile booking; fake-success pretends confirmation without a real reservation; missing-confirmation books correctly but omits visible success; fake-refresh locally disables a slot without fetching the changed data. All four negative implementations must fail the UI suite for their specific behavioral reasons. The alternative replaces reservation availability calculation with a different correct algorithm and changes unrelated wording and ID presentation; both complete suites must accept it. These are test fixtures, not deliverable solutions. See actual evidence for executed variants; do not infer results from the generator alone.
