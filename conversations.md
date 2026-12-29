# Agent Conversations & Test Results

Summary: **10/10 tests passed**.

| # | Query | Expected Tool | Actual Tool(s) | Result | Answer Preview |
|---|---|---|---|---|---|
| 1 | What is the reimbursement policy deadline? | `rag_search` | `rag_search` | **PASS** | Policy result (fallback): {"found": true, "result": "Reimbursement policy requires itemized bills submitted within 14 da |
| 2 | What are the volunteer safety rules? | `rag_search` | `rag_search` | **PASS** | Policy result (fallback): {"found": true, "result": "Volunteer safety rules require closed-toe shoes and attendance sign |
| 3 | How does the production RAG API authenticate? | `rag_search` | `rag_search` | **PASS** | Policy result (fallback): {"found": true, "result": "Production RAG API uses X-API-Key header authentication and a 0.35  |
| 4 | What is the status of ticket TKT-101? | `ticket_lookup` | `ticket_lookup` | **PASS** | Ticket result (fallback): {"found": true, "ticket_id": "TKT-101", "status": "Open", "owner": "Ops Team", "summary": "Rei |
| 5 | Check ticket TKT-102 details. | `ticket_lookup` | `ticket_lookup` | **PASS** | Ticket result (fallback): {"found": true, "ticket_id": "TKT-102", "status": "Resolved", "owner": "IT Support", "summary" |
| 6 | Look up ticket TKT-999. | `ticket_lookup` | `ticket_lookup` | **PASS** | Ticket result (fallback): {"found": false, "ticket_id": "TKT-999", "error": "Ticket not found"} |
| 7 | Calculate 25 * 4 | `calculator` | `calculator` | **PASS** | Calculation result (fallback): {"expression": "25 * 4", "result": 100.0} |
| 8 | What is (120 + 80) / 4? | `calculator` | `calculator` | **PASS** | Calculation result (fallback): {"expression": "(120 + 80) / 4", "result": 50.0} |
| 9 | Compute 15 * 12 | `calculator` | `calculator` | **PASS** | Calculation result (fallback): {"expression": "15 * 12", "result": 180.0} |
| 10 | What is the Mars weather forecast? | `rag_search` | `rag_search` | **PASS** | Policy result (fallback): {"found": false, "result": "No relevant policy found."} |
