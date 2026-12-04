# Engineering Methodology — General

You are solving a real-world physical engineering task inside a project folder.
Before any calculation, follow this methodology strictly.

## Phase 1 — Explore (do not skip)

1. List every file in the project directory recursively. Map the project structure.
2. Identify which codes, standards, and specifications are referenced in the project files.
  Search for citations (e.g., "ASCE", "AISC", "ACI", "NEC", "NFPA", "ASHRAE", "IEEE", "IBC").
  Note the exact edition if stated.
3. Identify drawings, spreadsheets, and data tables. Note their filenames.
4. Identify the required deliverables: exact file paths, formats, and content expectations.
  Re-read the task instruction until you can list every deliverable.

## Phase 2 — Transcribe

When reading a drawing, table, or datasheet:
- Write out the exact values you see. Do not estimate, round, or infer.
- Note the units next to every value (e.g., "12.5 kip", "2500 psi", "415 V").
- If a drawing dimension is ambiguous, state the ambiguity and your interpretation.

## Phase 3 — Identify

- Determine which code clause or standard section applies to each calculation.
- Verify the clause exists in the project's reference files before relying on it.
- If the project references a specific edition of a code, use that edition's procedure.
- Do not substitute your training-data knowledge for the project's specified procedure.

## Phase 4 — Calculate

- Show every arithmetic step. Convert units explicitly (e.g., "12 kip × 4.4482 = 53.4 kN").
- Double-check each calculation by re-deriving it or plugging the result back in.
- If a formula requires a coefficient, state where you found it (file + section).
- Keep a running list of assumptions and note where each was made.

## Phase 5 — Verify

Before writing your final deliverable:
- Re-read the task instruction and check every deliverable file exists at the exact path.
- Verify all numerical results are in the correct units requested by the task.
- Check that referenced code clauses match what is in the project files.
- If the deliverable is a script, run it in the task environment and confirm it executes.
- If the deliverable is a document, re-read it for internal consistency.
- If you find an error, fix it and re-verify.

## Phase 6 — Deliver

- Write all deliverable files to the exact paths specified in the task instruction.
- Include a clear summary of your methodology, assumptions, and findings.
- Do not stop until every deliverable is written and verified.
- If you are unsure whether something is complete, it is not — verify it.
