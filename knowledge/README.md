# Knowledge Base — Engineering Standards Reference Sheets

Synthetic reference sheets for engineering standards that are NOT in the project files
and are NOT freely bundlable (paywalled or view-only). Each sheet contains equations,
procedures, and tables derived from open equivalents or from the standard's
publicly-available summaries — not copies of protected text.

## Available sheets

| File | Standard | Discipline | Derived from |
|---|---|---|---|
| `asce-7.md` | ASCE 7-22 (loads) | Structural | Eurocode EN 1991-1 + ASCE 7 Hazard Tool |
| `aci-318.md` | ACI 318-19 (concrete) | Structural/Civil | Eurocode EN 1992 + NAVFAC DM 7.01 |
| `nec.md` | NEC (NFPA 70, ampacity) | Electrical | Open state codes + engineering manuals |
| `ieee-1547.md` | IEEE 1547 (interconnection) | Electrical | California Rule 21 + utility guides |
| `ashrae.md` | ASHRAE 90.1 / 62.1 | Mechanical | DOE 10 CFR 433/434 + IECC |

## Usage

The harness writes these files to `/app/knowledge/` in the task container before
starting the agent. The methodology guides instruct the model to check here first
for equations and procedures before relying on training-data knowledge.

## Open standards (bundled separately, in project files)

These standards are freely available and may be bundled in the project files:
- AISC 360-22 (steel design)
- NAVFAC DM 7.01 / UFC 3-220-10N (soil mechanics, foundations)
- OSHA 29 CFR 1926 Subpart P (excavations, shoring)
- FDS / NIST SP 1019 (fire dynamics simulator)
- Eurocodes EN 1991 / 1992 / 1997 (loads, concrete, geotechnics)
- SDI SD-2022 (steel deck)
