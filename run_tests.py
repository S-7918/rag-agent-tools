from agent import run_agent

TEST_CASES = [
    (1, "What is the reimbursement policy deadline?", "rag_search", "14 days"),
    (2, "What are the volunteer safety rules?", "rag_search", "closed-toe"),
    (3, "How does the production RAG API authenticate?", "rag_search", "X-API-Key"),
    (4, "What is the status of ticket TKT-101?", "ticket_lookup", "Open"),
    (5, "Check ticket TKT-102 details.", "ticket_lookup", "Resolved"),
    (6, "Look up ticket TKT-999.", "ticket_lookup", "not found"),
    (7, "Calculate 25 * 4", "calculator", "100"),
    (8, "What is (120 + 80) / 4?", "calculator", "50"),
    (9, "Compute 15 * 12", "calculator", "180"),
    (10, "What is the Mars weather forecast?", "rag_search", "No relevant"),
]

rows = []
passed_count = 0

for idx, query, expected_tool, expected_sub in TEST_CASES:
    res = run_agent(query)
    tools_used = [t["tool"] for t in res["trace"] if t.get("step") == "tool_call"]
    combined = res["answer"] + " " + " ".join(str(t.get("output", "")) for t in res["trace"])
    ok = (expected_tool in tools_used) and (expected_sub.lower() in combined.lower())
    status = "PASS" if ok else "FAIL"
    if ok:
        passed_count += 1
    print(f"[Test {idx}] {status} | tools={tools_used} | query={query}")
    rows.append((idx, query, expected_tool, ", ".join(tools_used) or "none", status, res["answer"].replace("\n", " ")[:120]))

md = [
    "# Agent Conversations & Test Results",
    "",
    f"Summary: **{passed_count}/{len(TEST_CASES)} tests passed**.",
    "",
    "| # | Query | Expected Tool | Actual Tool(s) | Result | Answer Preview |",
    "|---|---|---|---|---|---|",
]
for idx, q, exp, act, st, ans in rows:
    md.append(f"| {idx} | {q} | `{exp}` | `{act}` | **{st}** | {ans} |")

with open("conversations.md", "w", encoding="utf-8") as f:
    f.write("\n".join(md) + "\n")

print(f"\nSaved conversations.md ({passed_count}/{len(TEST_CASES)} PASS)")
