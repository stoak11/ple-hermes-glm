# PROGRESS — PLE Competition: ple-hermes-glm

**Date:** 2026-12-07  
**Branch:** master (commit c0ee6a5)  
**GitHub:** https://github.com/stoak11/ple-hermes-glm

## What was done (G0 + partial G2)

### 1. Methodology guides rewritten (all 5)

All 5 methodology guides in `methodology/` were comprehensively rewritten:

| File | Before | After | Key additions |
|---|---|---|---|
| `general.md` | 52 lines, 2.6 KB | ~120 lines, 7.8 KB | /app/knowledge/ reference, MCP apps guidance, concrete shell commands for exploration, detailed 6-phase process with examples |
| `structural.md` | 17 lines, 0.9 KB | ~150 lines, 8.8 KB | Wind load procedure (qz formula, Kz table, Cp values), seismic procedure (SDS/SD1, Cs, V, vertical distribution), diaphragm design, roof deck design, AISC 360-22 checks (flexure, shear, compression, combined), load combinations (LRFD/ASD), 2 worked examples |
| `civil.md` | 17 lines, 1.0 KB | ~130 lines, 9.5 KB | Bearing capacity (Terzaghi/Meyerhof, NAVFAC factors table), settlement (immediate + consolidation), shoring (OSHA soil types, pressures), compaction acceptance, foundation strategy, 2 worked examples |
| `electrical.md` | 19 lines, 1.1 KB | ~140 lines, 8.9 KB | Load calculations (NEC 220 demand factors), cable sizing (ampacity table, temp/fill derating, voltage drop), MV conveyance, interconnection/permission-to-operate, Division 26 specs, 2 worked examples |
| `mechanical.md` | 22 lines, 1.3 KB | ~160 lines, 10.9 KB | MEP routing (clash detection, worked example), FDS convergence (CFL), mesh resolution (D* calculation), HVAC load, life-cycle cost (PW formula), cooling water flushing, equipment equivalency, 3 worked examples |

**Design principle:** The guides teach the model HOW to find what it needs in the project
files (specific `grep` commands, `find` patterns, what to transcribe from each file type),
not WHAT to know. Each guide includes code-specific procedures with equations and worked
examples, so the model can follow the calculation steps rather than relying on training
data.

### 2. MCP relay fix (taskbridge.py)

**Issue:** `Relay._mcp` (line 893) returned HTTP 405 for all GET requests, blocking SSE
streams that the native Hermes MCP client may use for server-initiated notifications.
13 tasks depend on MCP apps (BIM, spreadsheet, email, documents).

**Fix:** Removed the GET 405 block. The relay now proxies GET requests to the task
container's MCP server, same as POST. The `session.http()` method already supports GET
with a timeout. The relay forwards `mcp-session-id`, `mcp-protocol-version`,
`content-type`, `accept`, `authorization`, and `last-event-id` headers in both directions.

**Before:** `if method == "GET" or method not in HTTP_METHODS: return 405`  
**After:** `if method not in HTTP_METHODS: return 405` (GET is in HTTP_METHODS)

### 3. Knowledge base (knowledge/)

Created `knowledge/` directory with 6 files (22.4 KB total):

| File | Standard | Derived from | Size |
|---|---|---|---|
| `README.md` | Index | — | 1.6 KB |
| `asce-7.md` | ASCE 7-22 (loads) | Eurocode EN 1991 + ASCE 7 Hazard Tool | 4.3 KB |
| `aci-318.md` | ACI 318-19 (concrete) | Eurocode EN 1992 + NAVFAC DM 7.01 | 3.8 KB |
| `nec.md` | NEC (ampacity) | Open state codes + engineering manuals | 3.6 KB |
| `ieee-1547.md` | IEEE 1547 (interconnection) | California Rule 21 + utility guides | 4.5 KB |
| `ashrae.md` | ASHRAE 90.1/62.1 | DOE 10 CFR 433/434 + IECC | 4.6 KB |

**serve.py** was patched to write these files to `/app/knowledge/` in the task container
before starting Hermes. The methodology guides reference `/app/knowledge/` so the model
knows to check there for equations before relying on training data.

### 4. Discipline detection fix (serve.py)

Added 6 keywords to the civil discipline detection list:
- "method package", "construction method", "safety regulation",
  "occupied floor", "shoring design", "retaining wall"

This fixes the frame-extension-method task (civil) which was previously undetected.
All 10 discipline detection tests now pass.

### 5. Mock model test

- `mock_model.py` starts an OpenAI-compatible server on port 4099
- Verified: `/v1/models` returns model list, `/v1/chat/completions` returns tool calls
- The mock returns a `terminal` tool call that writes `/app/hello.txt`
- All Python files compile without errors

### 6. GitHub repository

- Created: https://github.com/stoak11/ple-hermes-glm (private)
- Pushed: commit c0ee6a5, 14 files changed, 1546 insertions, 90 deletions
- Contains: serve.py, taskbridge.py, methodology/, knowledge/, mock_model.py,
  thinking_patch.py, task_env/, submission.yaml, README.md, LICENSE

## What remains

### G1 — Run the dev set with a real model (BLOCKED)

**Blocker:** Docker is not available on this machine. The dev set requires Docker to
run the task containers. HF_TOKEN is not set, so the dev set cannot be downloaded from
HuggingFace.

**To complete G1:**
1. Get Docker running (or use a machine with Docker)
2. Set HF_TOKEN (HuggingFace read token)
3. Start the model proxy: `kit/model_proxy/start.sh`
4. Run: `uv run python eval/run.py ../ple-hermes-glm --env-file local.env`
5. Measure the score and identify failing tasks
6. Export artifacts: `uv run python -m kit artifacts ../ple-hermes-glm --from <run>`

### G2 — MCP validation with a real model

The MCP relay fix (removing the GET 405) needs validation with a real MCP server in a
task container. The fix is based on the assumption that the native Hermes MCP client
uses POST with Mcp-Session-Id (no GET), but if it does use GET, the relay now allows it.

**To validate:**
1. Run a task with MCP apps (e.g., `data-center-site-model` or `engineers-estimate-check`)
2. Check the serve log for MCP errors
3. Verify the MCP tools are enumerated and callable

### G3 — Final submission

1. Run the full dev set with the real model (G1)
2. Score the artifacts: `uv run python eval/run.py --artifacts ../ple-hermes-glm`
3. Verify kit check passes: `uv run python -m kit check ../ple-hermes-glm`
4. Commit the artifacts
5. Push to the GitHub repo
6. Submit to the competition before January 5, 2027

## Blockers

- **Docker not available:** Cannot run the dev set or kit check locally.
- **HF_TOKEN not set:** Cannot download the dev set from HuggingFace.
- **No real model endpoint:** The submission uses `google-cloud/glm-5.2`, which
  requires a GCP proxy that is not available locally. The mock model verifies the
  harness flow but cannot produce real engineering output.

## File summary

```
ple-hermes-glm/
├── serve.py              (modified: KB injection, civil keywords)
├── taskbridge.py         (modified: MCP relay GET fix)
├── mock_model.py         (new: OpenAI-compatible mock for testing)
├── thinking_patch.py     (unchanged)
├── submission.yaml       (unchanged)
├── task_env/             (unchanged)
├── methodology/
│   ├── general.md        (rewritten: 7.8 KB)
│   ├── structural.md     (rewritten: 8.8 KB)
│   ├── civil.md          (rewritten: 9.5 KB)
│   ├── electrical.md     (rewritten: 8.9 KB)
│   └── mechanical.md     (rewritten: 10.9 KB)
└── knowledge/            (new)
    ├── README.md         (index)
    ├── asce-7.md         (ASCE 7 synthetic sheet)
    ├── aci-318.md        (ACI 318 synthetic sheet)
    ├── nec.md            (NEC ampacity tables)
    ├── ieee-1547.md      (IEEE 1547 interconnection)
    └── ashrae.md         (ASHRAE 90.1/62.1)
```
