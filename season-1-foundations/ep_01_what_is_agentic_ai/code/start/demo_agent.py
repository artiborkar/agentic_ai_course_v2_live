# """
# Ep 01 DEMO — watch a real AI AGENT (not a chatbot) work.

# We are NOT explaining how to build this yet (that's Ep 02-07). For now, just
# RUN it and watch the loop: the agent decides on its own whether to calculate
# or search, runs the tool, reads the result, and answers.

# Official docs (verify before teaching — June 2026):
#   - create_agent:  https://docs.langchain.com/oss/python/langchain/agents
#   - tools (@tool): https://docs.langchain.com/oss/python/langchain/tools

# Run:
#     python demo_agent.py

# Model: defaults to OpenAI. For a FREE local run, install Ollama
# (`ollama pull llama3.2`) and set DEMO_MODEL=ollama:llama3.2 in your .env.

# The code is split into numbered STEPS that match the README walkthrough.
# """

# from __future__ import annotations

# import os
# from dotenv import load_dotenv
# from rich import print
# import time
# from langchain_core.tools import tool
# from langchain.agents import create_agent   # v1 API (replaces create_react_agent)

# # STEP 1 — Load secrets from .env (never hardcode/log API keys).
# # TODO — build this in the video (README walkthrough STEP 1)
# ...


# # STEP 2 — Give the agent its first "hand": a calculator tool.
# # The function name + docstring + type hints become the tool's description,
# # which the model reads to decide WHEN to use it.
# @tool
# def calculator(expression: str) -> str:
#     """Do basic math. Example: '23 * 19 + 7'."""
#     # TODO — build this in the video (README walkthrough STEP 2)
#     ...


# # STEP 3 — Give it a second hand: a (mock) search tool, so the demo needs no key.
# @tool
# def search(query: str) -> str:
#     """Look up a simple fact on the web."""
#     # TODO — build this in the video (README walkthrough STEP 3)
#     ...


# def main() -> None:
#     # STEP 4 — Create the agent: a model + its tools. That's it.
#     # We tell it to ALWAYS use the tools so the loop is visible in the demo.
#     # TODO — build this in the video (README walkthrough STEP 4)
#     ...

#     # STEP 5 — Ask one question that needs BOTH tools.
#     # TODO — build this in the video (README walkthrough STEP 5)
#     ...

#     # STEP 6 — Stream each step so students SEE the loop (not just the final answer).
#     # TODO — build this in the video (README walkthrough STEP 6)
#     ...


# if __name__ == "__main__":
#     main()





















from __future__ import annotations

import os
from dotenv import load_dotenv
from rich import print
from langchain_core.tools import tool
from langchain.agents import create_agent

# STEP 1 — Load environment variables
load_dotenv()

MODEL = os.getenv("DEMO_MODEL", "ollama:llama3.2")

# STEP 2 — Calculator tool
@tool
def calculator(expression: str) -> str:
    """Do basic math. Example: '23 * 19 + 7'."""
    allowed = set("0123456789+-*/(). ")
    if not expression or not set(expression) <= allowed:
        return "Error: only basic arithmetic is allowed."
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception:
        return "Error: invalid expression."

# STEP 3 — Mock search tool
@tool
def search(query: str) -> str:
    """Look up a simple fact using a small mock database."""
    facts = {
        "capital of australia": "The capital of Australia is Canberra.",
        "capital of japan": "The capital of Japan is Tokyo.",
        "capital of india": "The capital of India is New Delhi.",
    }
    query = query.lower()
    for key, value in facts.items():
        if key in query:
            return value
    return "No result found in the mock search database."

def main() -> None:
    # STEP 4 — Create the agent
    agent = create_agent(
        model=MODEL,
        tools=[calculator, search],
        system_prompt=(
            "You are a helpful agent. For this demo, use the available "
            "tools to answer the user's question. Use search for factual "
            "questions and calculator for arithmetic. After receiving "
            "tool results, explain the answer clearly."
        ),
    )

    # STEP 5 — Ask a question that needs both tools
    question = (
        "Find the capital of Australia and calculate "
        "23 * 19 + 7. Use the available tools."
    )
    print(f"\n[bold cyan]USER:[/bold cyan] {question}\n")
    print("--- Watch the agent use tools and process their results ---\n")

    # STEP 6 — Stream the agent's progress
    for chunk in agent.stream(
        {"messages": [{"role": "user", "content": question}]},
        stream_mode="values",
    ):
        latest = chunk["messages"][-1]

        if getattr(latest, "tool_calls", None):
            for call in latest.tool_calls:
                print(
                    f"[yellow]TOOL CALL:[/yellow] "
                    f"{call['name']}({call['args']})"
                )
        elif getattr(latest, "type", "") == "tool":
            print(f"[green]TOOL RESULT:[/green] {latest.content}")
        elif getattr(latest, "type", "") == "ai" and latest.content:
            print(f"\n[bold green]AGENT:[/bold green] {latest.content}")

if __name__ == "__main__":
    main()