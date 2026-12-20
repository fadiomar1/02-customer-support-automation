# Project 02 requirement traceability

| Requirement | Implementation or demonstration |
|---|---|
| Inbound webhook and test inbox | FastAPI /webhooks/inbound; Next.js Inbox |
| External messaging if authorized, or documented mock | Email and WhatsApp are mock adapters only; local HTTP webhook real; no account approval/keys available |
| Structured classification | Qwen JSON schema, language, intent, sentiment, urgency, topic, confidence, sensitive |
| FAQ/policy retrieval and grounded draft | data/knowledge.json, knowledge.py, llm.py; exact approved source IDs and bilingual wording |
| Escalation and human review | workflow.py guardrails and review endpoints; Approvals |
| Sales pipeline, lead ownership, reminders | Lead table and Sales pipeline / Follow-ups pages |
| Persistent state, duplicate protection, retries | SQLAlchemy models and workflow state machine; audit and conflict handling |
| Dashboard and conversation history | Overview, Inbox, Conversations, Approvals, Sales pipeline, Follow-ups, Knowledge base, Audit trail |
| Action/audit tracking and usage | Audit and Outbound tables; model version, token counts, latency, local API fee |
| Safety, secrets and synthetic data | Local bearer auth, proxy allowlist, .gitignore, demo IDs, redaction, human approval, no production delivery |
| 20+ Arabic/English test messages and measured accuracy | 20 labeled rows (10 Arabic / 10 English); evaluate.py --live computes true model accuracy; not executed in delivery environment |
| Demonstration of priorities, uncertainty, duplicates, failures and follow-ups | docs/DEMO.md; automated deterministic smoke tests and fixture evaluation |
| Source, setup, architecture, documentation, testing | Complete archive, Windows scripts, README, docs, tests and data |

Real model evaluation and manual browser demonstration on Windows are outstanding at delivery. No claimed live-model accuracy, external service approval, real delivery or production readiness.
