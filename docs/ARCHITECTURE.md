# Architecture

```mermaid
flowchart LR
  A[Test inbox / inbound HTTP webhook] --> B[Validate and deduplicate]
  B --> C[(SQLite: received)]
  C --> D[Ollama Qwen: structured classification]
  D --> E{Sensitive or uncertain?}
  E -->|Yes| F[Escalated]
  E -->|No| G[Retrieve approved FAQ]
  G --> H[Qwen selects evidence and tone]
  H --> I{Supported?}
  I -->|No| F
  I -->|Yes| J[Bilingual grounded draft]
  J --> K[Human review]
  K -->|Approve| L[Atomic simulated outbound]
  K -->|Escalate| F
  D --> M[Sales lead and follow-up]
  B --> N[Audit and metrics]
  D --> N
  H --> N
  K --> N
```

Next.js client calls its same-origin server-side proxy. The proxy adds the private bearer token and forwards only allowlisted routes to FastAPI. FastAPI validates input through Pydantic, stores state through SQLAlchemy 2.x, and calls Ollama at the configured local endpoint. The classifier returns JSON validated by schema. A second structured model call selects exact source IDs and a permitted tone; the server composes the wording from the selected current bilingual approved text. This design intentionally limits generated factual claims. Unknown or unsupported questions are escalated, not guessed.

## Storage
- Message: UUID, unique channel/event ID, synthetic customer ID, redacted message, classification JSON, chosen evidence, draft, workflow status, timestamps, model usage and attempt count.
- Lead: customer ID, status, assigned team, follow-up timestamp.
- Audit: stage/action, message ID where applicable, timestamp and structured details.
- Outbound: unique message ID, approved body, reviewer role, sandbox mode and timestamp.

The database is created automatically under backend/data. A unique inbound key prevents repeat processing, and changed payloads for the same key get HTTP 409. CAS claims prevent concurrent workflow starts. Each stage commits before the next. Failed model calls may be retried (two attempts per model operation, at most three workflow attempts). A stale processing claim after ten minutes can be retried; active workflow claims cannot. SQLite is for local single-machine usage. Retries repeat classification; model usage on a message describes its latest workflow attempt, not cumulative failed billing. The audit retains stage events for every attempt.

High-priority complaints, sensitive/injection-like messages, unsupported language/intent, confidence below 0.7, missing or rejected evidence and unsupported answers escalate. Rule-based protection supplements but does not guarantee detection. Local prompt versions, model name, observed token counts and measured latency are recorded on successful calls. Local API fees are zero; compute and electricity are not estimated.

A human may revise a draft, escalate, change assignment or explicitly approve a saved draft. The approved state and simulated outbound row commit together. No external send adapter exists. Lead follow-ups are computed as due from saved timestamps (dashboard refresh, not a background push service). No actual CRM or messaging account is accessed.
