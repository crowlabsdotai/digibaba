# Ava evals (owner: Javad)

Tests the team's engine, **Amin's `amin/`** (the base), against scripted conversations. The persona under test is his (`SYSTEM_PROMPT` in `amin/agent.py`). As his engine grows, these tests are adapted to it.

## Run

```bash
# from the repo root; needs Ollama running + the engine's model pulled (ollama pull llama3.2:3b)
uv run Javad/evals/run_evals.py                      # logistics set, in-process against amin/agent.py
uv run Javad/evals/run_evals.py --priority P0        # demo-critical only
uv run Javad/evals/run_evals.py --id mem-01          # one scenario
uv run Javad/evals/run_evals.py --model qwen3.5:9b   # same engine and persona, different model
uv run Javad/evals/run_evals.py --mode http          # against his running server (:8787), reply checks only
uv run Javad/evals/run_evals.py --file Javad/evals/scenarios.yaml   # the city set
```

A report (Markdown + JSON) lands in `reports/`. Its "Not testable yet" section lists the scenario checks that need something the engine doesn't have yet. Treat it as the to-do list for the engine.

## Files

| File | What |
|---|---|
| `run_evals.py` | The runner. **agent** mode imports `amin/agent.py` and records when his web search fires, simulates internet on or off, and passes phone context. **http** mode talks to `amin/server.py`. |
| `scenarios_logistics.yaml` | 23 scenarios matched to his current persona and abilities: taking the lead, labels, counts, damage, memory, explicit search, style, safety, vision. |
| `scenarios.yaml` | 60 city-companion scenarios (see `../USE_CASES.md`). Most need tools the engine doesn't have yet. |
| `scenarios_extended.yaml` | Delivery and factory scenarios, for later. |
| `fixtures/` | Camera photos for the vision scenarios (still to be taken). |

## How expectations map onto the engine today

| Expectation | Engine today |
|---|---|
| `web_search` | His explicit search (fires on "search for", "look up", "google", …) |
| `look` | `agent.see()`. Skipped until a VLM is set and the fixture photo exists. |
| other tools (`directions`, `find_nearby`, …) | Skipped and listed as missing |
| reply checks, latency, fallback to the small model | Fully checked |
