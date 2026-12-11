# Ava persona (owner: Javad)

| File | What | How the engine uses it |
|---|---|---|
| [ava_system.md](ava_system.md) | Ava's main system prompt: who she is, how she speaks, when to use which tool, safety, accessibility | First system message, loaded once per session |
| [context_template.md](context_template.md) | Live context: time, location, heading, internet, navigation, recent places | Second system message, rebuilt every turn |
| [look_prompt.md](look_prompt.md) | Prompt for the vision call inside the `look` tool | Used by the `look` tool only |

**Recommended model settings (Qwen3-VL-8B-Instruct):**
- Main turns: temperature 0.5, `max_tokens` ~150.
- No "thinking" mode.
- Tool descriptions come from each tool's `SCHEMA` in [docs/CONTRACT.md](../../docs/CONTRACT.md). The prompt only says *when* to use them, so keep the two consistent.
- **Voice:** see Track C's voice pick (Kokoro, e.g. `af_heart`).

**Testing:** every rule here is covered by a scenario in [../evals/scenarios.yaml](../evals/scenarios.yaml). If you change a rule, run the scenarios again.
