
# RAG Agent with Tools (`rag-agent-tools`)

A tool-calling AI agent built in Python using Groq (`openai/gpt-oss-120b`) with three integrated tools (`rag_search`, `ticket_lookup`, `calculator`), step-by-step state trace logging, optional Langfuse observability, and an automated 10-case evaluation suite documented in `conversations.md`.

## Features
- **Three Specialized Tools**:
  - **`rag_search`**: Searches internal policy and architecture documents and returns cited snippets (`[source, p.X]`).
  - **`ticket_lookup`**: Retrieves support ticket status, owner, and summary by ticket ID (e.g., `TKT-101`).
  - **`calculator`**: Safely evaluates arithmetic expressions using Python's `ast` module (no unsafe `eval`).
- **Iterative Tool-Calling Loop**: Uses Groq's `tool_choice="auto"` with a `max_iterations=5` safeguard.
- **Deterministic Fallback Router**: If `GROQ_API_KEY` is missing, placeholder, or hits rate limits (`429`), the agent routes queries cleanly to the matching tool so tests and demos remain runnable.
- **Step-by-Step State Trace**: Records and prints every event (`start`, `tool_call`, `llm_error_fallback`, `final`) for full debugging visibility.
- **Optional Langfuse Tracing**: Supports Langfuse credentials via `.env` for cloud observability.
- **Automated 10-Test Suite**: `run_tests.py` runs 10 tool-routing and accuracy checks and outputs a pass/fail summary table to `conversations.md`.

## Tech Stack
- **Language**: Python
- **LLM API**: Groq (`openai/gpt-oss-120b`)
- **Observability**: Langfuse (optional)
- **Utilities**: `python-dotenv`, `pydantic`, `uv`

## Project Structure
```text
rag-agent-tools/
├── agent.py           # Tool implementations, Groq tool-calling loop, fallback router, state trace
├── run_tests.py       # 10-case evaluation script generating conversations.md
├── conversations.md   # Auto-generated 10-test pass/fail summary table
├── .gitignore         # Excludes .env, .venv/, __pycache__/, .pytest_cache/
└── README.md