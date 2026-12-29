import ast
import json
import operator
import os
from typing import Any

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# --- Sample Knowledge Base & Tickets ---
KB_DOCS = [
    {
        "source": "handbook.pdf",
        "page": 1,
        "text": "Reimbursement policy requires itemized bills submitted within 14 days of an event.",
    },
    {
        "source": "handbook.pdf",
        "page": 2,
        "text": "Volunteer safety rules require closed-toe shoes and attendance sign-in before field visits.",
    },
    {
        "source": "architecture.pdf",
        "page": 1,
        "text": "Production RAG API uses X-API-Key header authentication and a 0.35 similarity threshold.",
    },
]

TICKETS = {
    "TKT-101": {"status": "Open", "owner": "Ops Team", "summary": "Reimbursement claim pending receipt review"},
    "TKT-102": {"status": "Resolved", "owner": "IT Support", "summary": "API key rotation completed"},
    "TKT-103": {"status": "In Progress", "owner": "Events", "summary": "Bus booking for volunteer visit"},
}


# --- Tool Implementations ---
def rag_search(query: str) -> str:
    q_words = set(query.lower().split())
    scored = []
    for doc in KB_DOCS:
        overlap = len(q_words & set(doc["text"].lower().split()))
        scored.append((overlap, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    best_score, best_doc = scored[0]
    if best_score == 0:
        return json.dumps({"found": False, "result": "No relevant policy found."})
    return json.dumps(
        {
            "found": True,
            "result": f"{best_doc['text']} [{best_doc['source']}, p.{best_doc['page']}]",
        }
    )


def ticket_lookup(ticket_id: str) -> str:
    tid = ticket_id.strip().upper()
    if tid in TICKETS:
        return json.dumps({"found": True, "ticket_id": tid, **TICKETS[tid]})
    return json.dumps({"found": False, "ticket_id": tid, "error": "Ticket not found"})


_ALLOWED_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _safe_eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPS:
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPS:
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("Unsupported expression")


def calculator(expression: str) -> str:
    try:
        tree = ast.parse(expression, mode="eval")
        val = _safe_eval(tree.body)
        return json.dumps({"expression": expression, "result": val})
    except Exception as exc:
        return json.dumps({"expression": expression, "error": str(exc)})


TOOL_MAP = {
    "rag_search": rag_search,
    "ticket_lookup": ticket_lookup,
    "calculator": calculator,
}

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "rag_search",
            "description": "Search internal policy documents (reimbursement, safety, API auth).",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "ticket_lookup",
            "description": "Look up support ticket status by ID (e.g., TKT-101).",
            "parameters": {
                "type": "object",
                "properties": {"ticket_id": {"type": "string"}},
                "required": ["ticket_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Safely evaluate basic arithmetic expressions.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
            },
        },
    },
]


def _fallback_route(user_query: str, trace: list[dict[str, Any]]) -> str:
    """Deterministic fallback used only if Groq key is missing or hits 429."""
    q = user_query.lower()
    if "tkt-" in q:
        import re
        tid = re.search(r"tkt-\d+", q, re.IGNORECASE).group(0).upper()
        out = ticket_lookup(tid)
        trace.append({"step": "tool_call", "tool": "ticket_lookup", "args": {"ticket_id": tid}, "output": out})
        return f"Ticket result (fallback): {out}"
    if any(ch.isdigit() for ch in q) and any(op in q for op in ["+", "-", "*", "/"]):
        import re
        expr_match = re.search(r"[\d\(][\d\.\s\+\-\*/\(\)]+", user_query)
        expr = expr_match.group(0).strip() if expr_match else ""
        out = calculator(expr)
        trace.append({"step": "tool_call", "tool": "calculator", "args": {"expression": expr}, "output": out})
        return f"Calculation result (fallback): {out}"
    out = rag_search(user_query)
    trace.append({"step": "tool_call", "tool": "rag_search", "args": {"query": user_query}, "output": out})
    return f"Policy result (fallback): {out}"


def run_agent(user_query: str, max_iterations: int = 5) -> dict[str, Any]:
    trace: list[dict[str, Any]] = [{"step": "start", "query": user_query}]
    groq_key = os.getenv("GROQ_API_KEY", "").strip()

    if not groq_key or groq_key.startswith("your_"):
        answer = _fallback_route(user_query, trace)
        trace.append({"step": "final", "answer": answer, "mode": "fallback"})
        return {"answer": answer, "trace": trace}

    client = Groq(api_key=groq_key)
    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Use rag_search, ticket_lookup, or calculator whenever needed.",
        },
        {"role": "user", "content": user_query},
    ]

    try:
        for _ in range(max_iterations):
            resp = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOLS_SCHEMA,
                tool_choice="auto",
                temperature=0,
            )
            msg = resp.choices[0].message
            if not msg.tool_calls:
                answer = (msg.content or "").strip()
                trace.append({"step": "final", "answer": answer, "mode": "llm"})
                return {"answer": answer, "trace": trace}

            messages.append(msg)
            for tc in msg.tool_calls:
                fn_name = tc.function.name
                fn_args = json.loads(tc.function.arguments or "{}")
                result = TOOL_MAP[fn_name](**fn_args) if fn_name in TOOL_MAP else json.dumps({"error": "Unknown tool"})
                trace.append({"step": "tool_call", "tool": fn_name, "args": fn_args, "output": result})
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "name": fn_name,
                        "content": result,
                    }
                )
        answer = "Max iterations reached without a final answer."
        trace.append({"step": "final", "answer": answer, "mode": "llm"})
        return {"answer": answer, "trace": trace}
    except Exception as exc:
        trace.append({"step": "llm_error_fallback", "error": str(exc)[:120]})
        answer = _fallback_route(user_query, trace)
        trace.append({"step": "final", "answer": answer, "mode": "fallback"})
        return {"answer": answer, "trace": trace}


if __name__ == "__main__":
    sample = "What is the status of ticket TKT-101?"
    res = run_agent(sample)
    print("\n=== STATE TRACE ===")
    for event in res["trace"]:
        print(event)
    print("\n=== FINAL ANSWER ===")
    print(res["answer"])

