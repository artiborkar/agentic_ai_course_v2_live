# Ep 09 — LangGraph State, Schemas & Reducers (Student Notes)

**Level:** Core (90% of LangGraph bugs live here) · **Study time:** 75 min
**Goal:** Model agent state correctly with typed schemas and **reducers** — the single biggest source of LangGraph bugs, and the architecture skill employers probe.

---

## 1. State is first-class in LangGraph
The **state** is the shared data every node reads and updates. In Ep 07 we used the built-in `MessagesState`. Now we build our own and understand *exactly* how updates merge.

---

## 2. The key idea: how do node updates merge into state?
When a node returns `{"field": value}`, LangGraph must decide: **replace** the old value, or **combine** it? That decision is the **reducer**.

- **No reducer (default):** new value **overwrites** the old one.
- **With a reducer:** new value is **combined** with the old one (e.g. append to a list).

```python
from typing import Annotated, TypedDict
from operator import add

class State(TypedDict):
    # overwrite (default)
    current_step: str
    # combine: each update is ADDED to the list (append), not replaced
    logs: Annotated[list[str], add]
```

> **Two Python typing terms here (don't let them scare you):**
> - **`TypedDict`:** just a normal dictionary, but you declare which keys it has and their types up front. So `State` is a dict with `current_step` (text) and `logs` (a list of text). It's how LangGraph knows the "shape" of your state.
> - **`Annotated[type, extra]`:** attaches an extra instruction to a type. Here `Annotated[list[str], add]` means "this is a list of strings, **and** when updates come in, combine them using `add` (append)." That second part *is* the reducer.

> **The #1 bug:** you expect a list to grow, but every node *overwrites* it because you forgot the reducer. Symptom: "my messages/history keep disappearing." Fix: add the right reducer.

### The messages reducer
`MessagesState` uses `add_messages` — it appends new messages *and* handles updates/ids correctly. That's why Ep 07's messages "just appended."

```python
from langgraph.graph.message import add_messages
messages: Annotated[list, add_messages]
```

---

## 3. TypedDict vs Pydantic for state
- **TypedDict** — lightweight, fast, no validation (common default).
- **Pydantic model** — validation on state updates (catches bad data early; reuses your Ep 03 skills).
Use Pydantic when you want validation guarantees; TypedDict for speed/simplicity.

---

## 4. Build: multi-field state with custom reducers
`code/final/state_reducers.py`:
- a state with an overwrite field, an append list (`add`), and a custom reducer (e.g. keep max),
- nodes that update different fields,
- prints state after each step so you SEE merge behavior.

Run:
```bash
cd code/final
python state_reducers.py
```

**Expected output** (verified 30 Aug 2026 · langgraph 1.2.11 — LLM-free, deterministic):
```text
Final state:
{
    'current_step': 'two',
    'logs': ['did step one', 'did step two'],
    'highest_score': 5
}

Notice: logs has BOTH entries (append reducer), current_step is only 'two' (overwrite), highest_score is 5 (custom max).
```

### Code walkthrough (step by step)
| Step | What it does | Why it matters |
|---|---|---|
| **STEP 1** | `keep_max` custom reducer | A reducer is just `(old, new) -> merged` |
| **STEP 2** | `State` with 3 reducer types | overwrite vs append (`add`) vs custom |
| **STEP 3** | nodes return only changed fields | nodes emit a "delta", not the whole state |
| **STEP 4** | wire `one -> two` | two nodes touch the same fields |
| **STEP 5** | `.invoke()` + print final state | SEE overwrite/append/max merge live |

---

## 5. What you learned
- State is shared and first-class.
- **Reducers decide overwrite vs combine** — the root of most bugs.
- `add_messages`, `operator.add`, and custom reducers.
- TypedDict vs Pydantic state.

## 6. Self-check
1. What does a reducer do?
2. What happens to a list field with no reducer when two nodes update it?
3. Why does `MessagesState` append instead of overwrite?

## 7. Homework
`exercises.md` — write a custom reducer and reproduce + fix the "disappearing list" bug.

---

**Next (Ep 10):** State is the body — next we give the agent decision-making: **conditional routing and parallel nodes** so it chooses its own path.

---

## References & Verify (official docs · verified June 2026)
Master list: [`../../REFERENCES.md`](../../REFERENCES.md). Open them and verify it yourself.
- **Graph API (state, reducers, `add_messages`):** https://docs.langchain.com/oss/python/langgraph/graph-api
- **`add_messages` / `MessagesState`:** https://docs.langchain.com/oss/python/langgraph/graph-api

> Tested with: `langgraph` 1.2.11. Reducers/state APIs unchanged in v1.
