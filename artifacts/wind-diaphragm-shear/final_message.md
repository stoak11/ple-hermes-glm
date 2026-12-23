All deliverables verified. Here's a summary of what was built and delivered:

## Summary

**Task:** Design the roof diaphragm and shear wall lateral package for Building A2 at the Northern Divide Data Campus, implementing the DIAPH-MT 1.0 semi-rigid diaphragm analysis required by the structural design criteria.

**Key parameters extracted from documents:**
- V = 115 mph (AHJ letter), Exposure C, Risk Category III, Kzt = 1.19 (topographic study), Ke = 0.867 (ground elevation 3940 ft)
- q_h = 28.75 psf at mean roof height (28 ft), q_p = 29.37 psf at typical parapet (31 ft), q_p = 30.31 psf at screen wall (36 ft)
- 63 precast panels from the IFC federated model, 11 openings (including 1 field-cut not on the 2024 schedule)
- 73 piers (cantilever legs) with stiffnesses computed per criteria 5.5

**FEM solver:** Implemented bilinear quad membrane elements with anisotropic material (EAx=2900, EAy=13920 kip/ft, Ghat=12×G'), chord/collector bar elements, and spring supports. Verified against the VE-1 example (all values within tolerance: 240 elements, 273 nodes, reactions 10.02/9.98, max shear 185.5 plf, max chord 2.57 kips, max disp 0.1668 in).

**Design decisions:**
- Deck: D22-36/7-4 everywhere (G'=32.6 kip/in, ASD capacity 843 plf, $3.95/sf) — 1 distinct type (limit 4)
- Chords: PL3x3/8 (lightest section, all forces well under allowable)
- Max deflection: 0.4487 in (limit 0.55 in) ✓
- Max pier drift: 0.049 in (limit 0.84 in) ✓
- Convergence L2→L3: 0.23% (limit 5%) ✓
- Total cost: $211,120 (cap $310,000) ✓

**Conflicts resolved (documented in design_basis.md):** V=105→115 mph, Kzt=1.00→1.19, screen wall top 31→36 ft, field-cut opening on S14, re-entrant corner geometry, Hall B study excluded.

**B1 base connection:** Panel E201 exceeds the B1 capacity (16.48 vs 14.0 kips ASD); per KRS-CN 3.2 this requires a panel redesign outside this package, documented in the design basis.

**Deliverables in `output/submission.zip`:**
1. `lateral_schedule.xlsx` — 9 worksheets (DeckZones, ChordSchedule, Piers, ShearWalls, Diaphragm, Chords, Drift, Convergence, Cost)
2. `diaphragm_plan.dxf` — plan view with all required layers
3. `constraint_register.xlsx` — 80 rows citing genuine clauses from the governing documents
4. `calculations.pdf` — calculation package with wind pressures, reactions, shears, chords, convergence, deflections, cost, and VE-1 verification
5. `design_basis.md` — design basis with both required tables and 6 documented document conflicts