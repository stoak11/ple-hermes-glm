# ple-hermes-glm: Hermes Agent on GLM 5.2 with Engineering Methodology

Wraps [hermes-agent](https://github.com/NousResearch/hermes-agent) (`v0.22.2`) as a
harness running on the Google-sponsored `google-cloud/glm-5.2` model, with
discipline-aware engineering methodology injection for the Physical-Engineering's
Last Exam competition.

## What it does

For each task, `serve.py`:

1. Detects the engineering discipline (structural, civil, electrical, mechanical)
   from the task instruction using keyword frequency classification.
2. Prepends a discipline-specific engineering methodology guide to the instruction,
   teaching the model how to explore project files, transcribe values, identify
   applicable code clauses, calculate with explicit unit conversions, verify
   deliverables, and deliver complete output.
3. Creates an isolated Hermes home directory with `config.yaml` and the `task_env`
   plugin.
4. Starts a `taskbridge.Relay` so the `hermes` subprocess communicates with the
   task container over local HTTP.
5. Runs `hermes chat --query-file <instruction> --format stream-json` with a
   `--run-budget` sized to wrap up before the task deadline.
6. Returns Hermes's final response as `final_message` and logs token usage.

The `task_env/` plugin implements a custom Hermes terminal backend that executes
every shell command inside the task container via the relay. Because Hermes runs
its file tools (`read_file`, `write_file`, `patch`, `search_files`) through the
terminal backend, file operations automatically target the task container too.

## Methodology injection

The `methodology/` directory contains:

| File | Purpose |
| --- | --- |
| `general.md` | 6-phase engineering methodology: explore, transcribe, identify, calculate, verify, deliver |
| `structural.md` | Structural engineering addendum (ASCE 7, AISC, ACI, seismic/wind loads) |
| `civil.md` | Civil engineering addendum (foundations, settlement, site layout, geotechnical) |
| `electrical.md` | Electrical engineering addendum (NEC, cable sizing, load calculations) |
| `mechanical.md` | Mechanical engineering addendum (MEP routing, HVAC, fire resistance, cost) |

The methodology teaches the model **how to find what it needs** in the project
files — not what to know. This is the key architectural choice: instead of
hard-coding engineering knowledge, the harness injects a process guide that
adapts to whatever codes, standards, and data the task container contains.

## Files

| File | Purpose |
| --- | --- |
| `submission.yaml` | Clones hermes-agent v0.22.2, installs it, patches thinking, runs serve.py |
| `serve.py` | Generates per-task Hermes config, injects methodology, launches hermes |
| `methodology/` | Discipline-specific engineering methodology guides |
| `thinking_patch.py` | Install-time patch for thinking block preservation |
| `task_env/` | Hermes terminal backend plugin routing shell/file ops to the task container |
| `taskbridge.py` | Serve protocol and local HTTP relay |

## Customizing

To switch models, change `model_api` in `submission.yaml` to any model in
[`docs/models.md`](../../docs/models.md). `serve.py` routes Claude models
(`google-cloud/claude-*`, or `anthropic/<model>` in a local run with your own
`ANTHROPIC_API_KEY`) through Hermes's native Anthropic provider, and all other
models through its OpenAI-compatible provider using `MODEL_BASE_URL`.

In `serve.py`, you can also tune `MAX_TURNS` (maximum tool-calling turns,
500 by default as in Hermes, so the task's time limit ends a run),
`BUDGET_MARGIN_SEC` (how early before the task deadline Hermes is told to wrap
up), `AUX_TIMEOUT_SEC` (the timeout of the compressor's summary call),
`REQUEST_TIMEOUT_SEC` and `STREAM_IDLE_SEC` (the model calls' timeouts), and
`DISABLED_TOOLSETS`.
