# Campus Lab Reservation — Spring Cloud cross-device exercise

An intermediate full-stack exercise with an independently runnable starter and one complete reference solution. Desktop availability query and mobile reservation operate against an identical backend, with database-enforced concurrency control. All business data is fictional.

## Package
- [TASK.md](TASK.md): scenario, requested implementation, fixed fixture, public API and acceptance contract.
- [initial/README.md](initial/README.md): starting workspace; desktop functionality already runs, booking is intentionally unfinished.
- [reference/README.md](reference/README.md): runnable reference workspace with completed Spring Cloud services and Vue frontend.
- [verifier/README.md](verifier/README.md): independent executable black-box API/browser verifier and negative/alternate implementation generator.
- [SOURCES.md](SOURCES.md), [LICENSE](LICENSE): original material and dependency/rights declaration; dependency manifest in evidence.
- [evidence/README.md](evidence/README.md): actual verification environment, commands, results, logs and screenshots.

## Quick start
Requires JDK 17+, Maven 3.9+, Node 22+ and npm, Bash 4.3+, curl; or Docker Engine and Compose V2. From either initial or reference:
```bash
mvn -B package
(cd frontend && npm ci --no-audit --no-fund && npm run build)
./run-local.sh
```
Web: http://127.0.0.1:5173. Public Gateway: http://127.0.0.1:8080. Restart the booking service or the isolated workspace before repeating acceptance on fixed test dates. The H2 demo database is deliberately in-memory; browser refresh does not reset it, the service restart does. Do not run against real data.

For Compose, use `docker compose -p lab-reference up --build --wait` within reference, or a different project name in initial. Stop the test project with `docker compose -p lab-reference down` when finished. Source provides Docker Compose, but the initial cloud executor has no Docker; native JDK17/Node+actual HTTP/browser verification was performed. The subsequent GitHub Actions Compose run passed on the tested source commit. [Final complete CI evidence, Node 24 Actions](evidence/compose-ci-node24/README.md) includes the exact runtime versions, original build/service/test logs, browser screenshots, explicit rejection of four defective implementations, and a separate correct alternative passing. Earlier CI evidence is retained as historical evidence.

## Testing
Run initial baseline (pass), initial full (expected fail because booking intentionally incomplete), then reference full (pass). See verifier README for exact commands, independent fixtures and test variants. The native evidence shows API functionality, concurrent duplicate protection, cross-device state, conflict refresh, failure retention/retry and desktop regression, and proves the verifier rejects two defective variants and accepts another correct implementation.
