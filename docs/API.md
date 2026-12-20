# API

Base URL: http://127.0.0.1:8001. GET /health is public; all other application endpoints require Authorization: Bearer <SUPPORTFLOW_TOKEN>. Never commit the token.

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Local API health and sandbox flag |
| POST | /webhooks/inbound | Receive, validate, deduplicate, classify and draft/escalate |
| GET | /messages | List (customer_id, limit optional) |
| GET | /messages/{id} | Detail, audit, simulated outbound |
| POST | /messages/{id}/retry | Retry failed/received or stale processing |
| POST | /messages/{id}/assign | Update assignee |
| POST | /messages/{id}/review | Save draft, escalate or confirm approval |
| GET | /leads | List sales leads |
| PUT | /leads/{customer_id} | Status, team and follow-up timestamp |
| GET | /knowledge | Approved FAQ and policies |
| GET | /audit | Audit trail |
| GET | /metrics | Workflow, classification, token and latency metrics |

## Windows inbound example
Run from project root after setup and backend start. The webhook is synchronous: allow sufficient time for local inference.

```powershell
$token = ((Get-Content .\backend\.env | Where-Object { $_ -match '^SUPPORTFLOW_TOKEN=' } | Select-Object -First 1) -split '=', 2)[1]
$headers = @{Authorization = "Bearer $token"}
$body = @{event_id='example-01';customer_id='demo-01';channel='test';text='I would like pricing for the Pro plan.'} | ConvertTo-Json -Compress
$result = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8001/webhooks/inbound' -Headers $headers -ContentType 'application/json' -Body $body -TimeoutSec 510
$result | ConvertTo-Json -Depth 12
```

Reuse `$body` for an idempotency demonstration. A distinct payload needs a distinct event ID. Allowed channels: test, email_mock, whatsapp_mock. Customer identifiers must begin with demo-. There is no live email or WhatsApp API credential, and no production send.

Sample review body for a pending message: `{"reviewer":"Support agent","action":"approve","confirm":true}`. For a human-edited draft first use `{"reviewer":"Support agent","action":"save_draft","text":"Your verified reply"}`; then separately approve. Escalation action: `{"reviewer":"Supervisor","action":"escalate"}`.

Lead update: `{"status":"qualified","assignee":"Sales","follow_up_at":"2026-12-20T09:00:00Z"}`. Follow-up must have timezone or be null. Valid status values: new, contacted, qualified, won, lost. API responses: 401 unauthorized, 422 invalid, 404 missing, 409 conflicts, 200 accepted with explicit workflow status including failed/escalated.
