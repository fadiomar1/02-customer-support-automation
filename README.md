# SupportFlow AI

GRIDS APPS — AI & Automation Stack Engineering — Project 02: AI-powered customer support and sales automation.

SupportFlow receives inbound synthetic customer messages, classifies them with local Qwen, retrieves approved knowledge, drafts an English or Arabic response, routes it for human approval or escalation, and records its workflow in SQLite. Sales leads, follow-up reminders and simulated outbound replies are tracked in an English-language green-and-white dashboard.

## Start on Windows

Prerequisites: Python 3.13, Node.js 24, npm and Ollama with `qwen3.5:4b` already present. The Ollama service should be running on port 11434. No model download or paid API key is needed.

Extract the archive into the existing project parent directory. It merges into `SupportFlow-AI`; keep the existing .git, .venv and data files. Run from the project root:

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

Then use **two separate terminals**, both at the project root:

```powershell
powershell -ExecutionPolicy Bypass -File .\start-backend.ps1
```

```powershell
powershell -ExecutionPolicy Bypass -File .\start-frontend.ps1
```

Open http://127.0.0.1:3001. Local API Swagger: http://127.0.0.1:8001/docs. Setup creates a shared local bearer token, installs dependencies and initializes tables. It reuses an existing virtual environment. No credentials, virtual environment, dependency folder or generated database is shipped.

## Quick demonstration

1. Select **Inbox**, then a sample message (e.g. Sales), then **Receive & process**. It may take a few minutes on CPU.
2. Inspect structured classification, source evidence, suggested reply, model usage and audit trace.
3. Edit/save if needed, check the human approval box, and click **Approve & simulate send**. No real customer is contacted.
4. Resubmit the identical event ID and payload to test idempotency. Use **New event ID** before creating another message.
5. Try Complaint, Arabic inquiry and Unclear; review escalation or failure reasons.
6. Track a sales lead and set a past follow-up time to show a due reminder.

## Verify

```powershell
powershell -ExecutionPolicy Bypass -File .\test.ps1
```

For real model evaluation on the 20 labeled Arabic/English synthetic messages:

```powershell
cd backend
.\.venv\Scripts\python.exe evaluate.py --live --output ../docs/evaluation-live.json
```

This runs the actual model and writes per-field accuracy, exact accuracy, failed cases and trace data. It may take many minutes. The report is excluded from Git by default; review it before adding it to a submission. Fixture-only evaluation does **not** measure Qwen accuracy.

## Documentation

- [Architecture and data](docs/ARCHITECTURE.md)
- [API and webhook examples](docs/API.md)
- [Requirements traceability](docs/REQUIREMENTS.md)
- [Test scope and evidence](docs/TESTING.md)
- [Demonstration checklist](docs/DEMO.md)
- [Arabic quick start](docs/QUICKSTART-AR.md)

## Safety and scope

This is an educational sandbox using fictional Evergreen Tech FAQs and synthetic customers, not a production customer support system. Email and WhatsApp use mock channels because real account access and permission have not been provided. The inbound authenticated HTTP webhook is real. Human approval records an outbound simulation only. Never submit real personal data, payment details or secrets. The local shared bearer token is not multi-user authentication; keep both servers bound to localhost. Live Qwen confidence is self-reported, not calibrated. High-risk, unsupported and low-confidence messages require human review. No production delivery is implemented. 
