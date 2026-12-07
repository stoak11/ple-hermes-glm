# Engineering Methodology — General

You are solving a real-world physical engineering task inside a project folder inside a
Linux container with no internet access. Your terminal and file tools operate inside the
task container. A `taskbridge.Relay` proxies your commands.

**Reference sheets** for common engineering standards are available at `/app/knowledge/`
in the task container. Check there for equations and procedures before relying on your
training data — the sheets contain the specific formulas, coefficients, and step-by-step
procedures you will need. If a standard is not in `/app/knowledge/` or the project files,
state explicitly which standard and section you are relying on and use the most
conservative interpretation.

## Phase 1 — Explore (do not skip, do not estimate)

1. List every file in the project directory recursively:
   `find /app -type f 2>/dev/null | head -200` — map the full project structure.
   If the project root is not `/app`, find it: `ls -la /` and look for project directories.
2. Identify which codes, standards, and specifications are referenced:
   `grep -rn "ASCE\|AISC\|ACI\|NEC\|NFPA\|ASHRAE\|IEEE\|IBC\|AASHTO\|NAVFAC\|OSHA\|FDS\|SMACNA\|SDI\|Eurocode\|EN 199\|UFC" /app --include="*.md" --include="*.txt" --include="*.pdf" --include="*.json" --include="*.yaml" --include="*.yml" -l 2>/dev/null`
   Note the exact edition if stated (e.g., "ASCE 7-22", "AISC 360-22", "NEC 2023").
3. Identify drawings, spreadsheets, and data tables:
   `find /app -name "*.xlsx" -o -name "*.xls" -o -name "*.csv" -o -name "*.dwg" -o -name "*.ifc" -o -name "*.json" -o -name "*.dxf" 2>/dev/null`
   For each, note what it contains (structural model, load schedule, geotechnical data).
4. Identify the required deliverables. Re-read the task instruction carefully:
   - What exact file paths must exist? List them.
   - What format (Python script, Word doc, zip, IFC model, spreadsheet)?
   - What content is expected in each deliverable?
   - Is there a `final_message` requirement (must the final answer contain a summary)?
   List every deliverable before proceeding. A missing deliverable scores zero.

## Phase 2 — Transcribe (write exact values, never estimate)

When reading a drawing, table, datasheet, or specification:
- Write out the exact values you see. Do not round, estimate, or infer.
- Note units next to every value: "12.5 kip", "2500 psi", "415 V", "0.85", "15 psf".
- If a value is in mixed units, convert explicitly: "12 kip × 4.4482 = 53.4 kN".
- If a drawing dimension is ambiguous, state the ambiguity and your interpretation.
- For spreadsheets (xlsx, csv), read every relevant cell — do not skip columns or rows.
  Use `python3 -c "import openpyxl; wb=openpyxl.load_workbook('file.xlsx'); ..."` or
  `python3 -c "import csv; ..."` to extract values programmatically.
- For drawings (IFC, DWG), use the project's provided tools or scripts to extract
  coordinates and dimensions. Do not eyeball dimensions from a rendered image.
- For geotechnical reports, transcribe the boring log values: N-values, moisture content,
  unit weight, Atterberg limits, and the groundwater elevation.

## Phase 3 — Identify (find the exact code clause)

- Determine which code clause or standard section applies to each calculation.
- Verify the clause exists in the project's reference files before relying on it:
  `grep -rn "<clause number or keyword>" /app --include="*.md" --include="*.txt" 2>/dev/null`
- If the project references a specific edition of a code, use that edition's procedure.
  Do not substitute your training-data knowledge for the project's specified procedure.
- Check `/app/knowledge/` for synthetic reference sheets of common standards.
- Keep a running list of assumptions and note where each was made. Every assumption
  must state: (a) what was assumed, (b) why, and (c) which file or section it was
  derived from (or "no project source — engineering judgment").

## Phase 4 — Calculate (show every step)

- Show every arithmetic step explicitly. Do not skip intermediate steps.
- Convert units explicitly at each step: "12 kip × 4.4482 = 53.4 kN".
- If a formula requires a coefficient, state where you found it (file + section).
- Double-check each calculation by re-deriving it or plugging the result back in.
- Use Python for complex calculations — write a script and run it:
  `python3 -c "print(12 * 4.4482)"` or write a script to a file and run it.
- For iterative calculations, show the first iteration's steps and the final result.
- Round only at the final step, and round to the precision the task or code requires.
- For load combinations, state which combination governs (highest or critical).
- If the calculation involves a table lookup (e.g., ampacity, bearing capacity factors),
  state the table source and the exact row/column used.

## Phase 5 — Verify (check before delivering)

Before writing your final deliverable:
- Re-read the task instruction and check every deliverable file exists at the exact path.
  `ls -la <deliverable_path>` — confirm each file is present and non-empty.
- Verify all numerical results are in the correct units requested by the task.
- Check that referenced code clauses match what is in the project files.
- If the deliverable is a script, run it in the task environment and confirm it executes
  without errors: `python3 <script_path>` — fix any errors and re-run.
- If the deliverable is a document (docx, md, txt), re-read it for internal consistency:
  - Do the numbers in the body match the numbers in the tables?
  - Are all assumptions stated?
  - Is every section referenced in the task instruction covered?
- If the deliverable is a zip, verify it contains every expected file:
  `cd <dir> && zip -r <output>/submission.zip <contents>` then `unzip -l <zip_path>`.
- If the deliverable is an IFC model, verify it loads: `python3 -c "..."` or use the
  project's validation script.
- If a clash detection script is provided, run it on your solution before delivering.
- If you find an error, fix it and re-verify. Do not deliver a known error.

## Phase 6 — Deliver (write every file, every time)

- Write all deliverable files to the exact paths specified in the task instruction.
  Do not write to a different path, even if the content is correct.
- If the task says `/filesystem/...`, write to `/filesystem/...`.
- If the task says `/app/files/`, ensure the full path exists:
  `mkdir -p /app/files/output && cp <your_file> /app/files/output/`
- Include a clear summary of your methodology, assumptions, and findings in the
  deliverable or in a cover memo. For rubric tasks, the final_message should contain
  a complete summary — the judge reads it.
- Do not stop until every deliverable is written and verified.
- If you are unsure whether something is complete, it is not — verify it.
- After writing all deliverables, list them one final time:
  `ls -la <each deliverable path>` — confirm they all exist and are non-empty.

## MCP applications (email, documents, spreadsheets, CAD)

Some tasks expose MCP applications (e.g., a BIM model, a spreadsheet, email, a document
editor) through the `mcp_servers` configured in your Hermes session. If the task
involves interacting with a document, spreadsheet, or drawing that is served by an MCP
app, use the MCP tools to read and manipulate it. The MCP relay proxies your requests
to the task container's MCP server. Common MCP tools include:
- `tools/list` — enumerate available tools and their schemas.
- `tools/call` — invoke a tool with arguments.
- Spreadsheet tools: read cells, write cells, get formulas, set values.
- BIM/CAD tools: get elements, set properties, export models.
- Document tools: read content, insert text, replace text, export.
Do not try to read the MCP-served files with `cat` or `open` — use the MCP tools.
