# Verification

Executed in the delivery Linux environment:
- Backend pytest: 20 passed, two dependency deprecation warnings (see pytest-results.txt). Tests include deterministic mocked model, validation, auth, escalation, deduplication, retry, lead updates, approval, persistence, and model adapter schema/error handling.
- TypeScript: passed (typecheck.txt).
- Next.js optimized production build: passed (next-build.txt).
- Fixture workflow evaluation: 20 labeled cases (10 English and 10 Arabic), with expected structured classifications injected and draft selection mocked. Results in evaluation-fixture.json. This establishes reproducibility of orchestration, not model quality. Exact classification match in fixture mode is 100% by construction.
- HTTP end-to-end smoke: passed (http-smoke.txt). A running production Next.js process forwarded requests to a running FastAPI process, which invoked a local mock Ollama HTTP service. Verified frontend HTML, grounded draft, duplicate event, approval, simulated outbound, leads, audit and access checks. This is not a real-model or interactive browser test.
- Browser activity was attempted, but this environment's Chromium executable could not launch (browser-smoke.txt). Visual and interaction QA on Windows remain to be performed.

Actual Qwen classification/drafting is not measured here: the local user Ollama endpoint is not accessible from this environment. To measure, use evaluate.py --live as instructed in README. Failure cases are included in the denominator; report language, intent, sentiment, urgency, topic, sensitive and exact-match accuracy. Review draft evidence, latency, escalation and failures in the resulting 20 rows. No external account or live customer delivery was tested. Windows PowerShell scripts were authored but cannot be executed in this Linux environment.

The classification test data is illustrative and synthetic, not representative production traffic. Report numeric live accuracy only after executing the real evaluation.
