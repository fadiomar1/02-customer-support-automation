# Windows Verification - SupportFlow AI

Date: 2026-12-20

## Automated Tests
- Backend: 20 passed, 1 deprecation warning
- TypeScript: Passed
- Next.js production build: Passed

## Manual Verification
- Sales lead classification: Passed
- Human approval and simulated outbound: Passed
- High-priority complaint escalation: Passed
- Duplicate event detection: Passed
- Customer support classification: Passed
- Arabic classification: Passed
- Unsupported inquiry escalation: Passed
- Sales pipeline and follow-up reminder: Passed

## Live Qwen Evaluation
- Model: qwen3.5:4b via Ollama
- Classified: 20/20 synthetic messages
- Language accuracy: 100%
- Intent accuracy: 95%
- Sentiment accuracy: 65%
- Urgency accuracy: 80%
- Topic accuracy: 85%
- Sensitive classification accuracy: 95%
- Exact match accuracy: 35%
- Pending review: 12
- Escalated: 8
- Failed workflows: 0

Results were measured locally on Windows.
External message delivery remains simulated.
