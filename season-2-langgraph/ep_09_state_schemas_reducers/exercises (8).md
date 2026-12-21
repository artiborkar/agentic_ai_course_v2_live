# Ep 09 — Exercises

1. Add a `seen_ids: Annotated[set, ...]` with a custom reducer that unions sets (dedup).
2. Reproduce the "disappearing list" bug: remove the `add` reducer from `logs`, run, observe. Then fix it.
3. Write a custom reducer that keeps only the **last 5** items of a list (a tiny context-window cap — preview of Ep 13).
4. Convert `State` to a Pydantic model and add validation (e.g. `highest_score >= 0`).
5. **Interview:** "What is a reducer in LangGraph and why does it matter?" — 3 sentences.

## Solution hints
- Union reducer: `lambda a, b: a | b`.
- Capped list: `lambda old, new: (old + new)[-5:]`.
- Reducer answer: it defines how a node's update merges into state (overwrite vs combine); wrong/missing reducers cause most state bugs (lost history, overwritten lists).
