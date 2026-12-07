# Civil Engineering Methodology

Typical codes: NAVFAC DM 7.01 / UFC 3-220-10N (soil mechanics, open/bundlable),
ASCE 7 (loads), ACI 318 (concrete foundations), OSHA 29 CFR 1926 Subpart P
(excavations, open), AASHTO (bridges), local municipal codes.

**Check `/app/knowledge/aci-318.md`** for concrete foundation equations if ACI 318
is not in the project files. NAVFAC DM 7.01 should be in the project files (open standard).

## Bearing capacity (NAVFAC DM 7.01)

1. Read the geotechnical report for soil properties:
   - c (cohesion, psf or kPa), phi (friction angle, degrees), gamma (unit weight, pcf or kN/m3)
   - Groundwater elevation and soil layering from boring logs
   - N-values (SPT), Atterberg limits, and moisture content if available
2. For shallow foundations, calculate the ultimate bearing capacity:
   - **Strip footing** (Terzaghi):
     `qu = c * Nc + gamma * Df * Nq + 0.5 * gamma * B * Ngamma`
   - **Square footing** (Meyerhof):
     `qu = 1.3 * c * Nc + gamma * Df * Nq + 0.4 * gamma * B * Ngamma`
   - **Rectangular footing** (B x L):
     `qu = c * Nc * (1 + 0.3 * B/L) + gamma * Df * Nq * (1 + 0.2 * B/L) + 0.5 * gamma * B * Ngamma`
   - Bearing capacity factors (NAVFAC DM 7.01, Table 1):
     ```
     phi=10deg: Nc=9.61,  Nq=3.04,  Ngamma=1.22
     phi=20deg: Nc=17.69, Nq=6.98,  Ngamma=3.87
     phi=30deg: Nc=30.14, Nq=18.40, Ngamma=22.40
     phi=35deg: Nc=42.92, Nq=33.30, Ngamma=44.75
     phi=40deg: Nc=75.31, Nq=64.20, Ngamma=109.40
     ```
3. Calculate the allowable bearing capacity:
   `qa = qu / FS`  (FS = 3 for general shear, FS = 2.5 for net — verify from the project)
   For local shear failure (loose soils): reduce c to 2/3*c and use modified N-factors.
4. Check the applied bearing pressure against qa:
   - Concentric load: `q = P / (B * L) <= qa`
   - Eccentric load: `q_max = P/(B*L) + 6*M/(B*L^2) <= qa`  (for one-way eccentricity)
5. Apply groundwater correction: if groundwater is above the footing base,
   use the submerged unit weight `gamma_prime = gamma_sat - gamma_w` for the gamma
   terms below the water table.

**Worked example** (spread footing):
```
Strip footing: B = 8 ft, Df = 3 ft
Soil: phi = 30deg, c = 0, gamma = 120 pcf, groundwater below footing
Nc = 30.14, Nq = 18.40, Ngamma = 22.40  (NAVFAC DM 7.01, phi=30deg)
qu = 0 + 120 * 3 * 18.40 + 0.5 * 120 * 8 * 22.40
qu = 6,624 + 10,752 = 17,376 psf
qa = 17,376 / 3 = 5,792 psf = 5.79 ksf
```

## Settlement (NAVFAC DM 7.01)

1. **Immediate (elastic) settlement**:
   `Si = q * B * (1 - mu^2) * If / Es`
   - q = net applied pressure (psf or kPa)
   - B = footing width (ft or m)
   - mu = Poisson's ratio (0.30 for sand, 0.35 for silt, 0.40 for clay)
   - If = influence factor (0.5 to 1.0, depends on footing shape and rigidity)
   - Es = soil elastic modulus (psf or kPa, from geotechnical report)
   - For sands, Es approx 500 * N (psf, where N = SPT N-value) — verify from the report.
2. **Consolidation settlement** (for clay/silt, one-dimensional):
   - Determine the preconsolidation pressure sigma_p from oedometer data.
   - If `sigma_prime = sigma_0 + delta_sigma < sigma_p` (overconsolidated):
     `S = H * Cr/(1+e0) * log10(sigma_prime/sigma_0)`
   - If `sigma_prime > sigma_p` (exceeds preconsolidation):
     `S = H * Cr/(1+e0) * log10(sigma_p/sigma_0) + H * Cc/(1+e0) * log10(sigma_prime/sigma_p)`
   - H = layer thickness, Cc = compression index, Cr = recompression index
   - e0 = initial void ratio, sigma_0 = initial effective overburden pressure
   - Cr approx 0.1 * Cc (typical, verify from the report)
   - Cc approx 0.009 * (LL - 10) (empirical, for clays with liquid limit LL — verify)
3. **Total settlement** = immediate + consolidation (+ secondary creep for organics).
4. Check against the project's allowable settlement:
   - Typically: differential <= 1 inch (1/300 to 1/500 of span)
   - Total: <= 2 inches for shallow foundations on soil — verify from the spec.

**Worked example** (consolidation settlement):
```
H = 10 ft clay layer
sigma_0 = 1000 psf, delta_sigma = 500 psf -> sigma_prime = 1500 psf
sigma_p = 1200 psf (preconsolidation)
Cc = 0.30, Cr = 0.03, e0 = 1.0
Since sigma_prime (1500) > sigma_p (1200): two-part calculation
  Part 1 (recompression): S1 = 10 * 0.03/2 * log10(1200/1000)
    = 10 * 0.015 * 0.0792 = 0.0119 ft = 0.143 in
  Part 2 (virgin): S2 = 10 * 0.30/2 * log10(1500/1200)
    = 10 * 0.15 * 0.0969 = 0.145 ft = 1.74 in
  Total: S = 0.143 + 1.74 = 1.89 in
```

## Shoring / excavation (OSHA 29 CFR 1926 Subpart P)

1. Classify the soil type from the geotechnical report:
   - **Type A**: cohesive, unconfined compressive strength >= 1.5 tsf, no fissures,
     not previously disturbed. Slope: 3/4H:1V (53deg).
   - **Type B**: cohesive, 0.5 <= UCS < 1.5 tsf, or granular with some cohesion,
     or previously disturbed Type A. Slope: 1H:1V (45deg).
   - **Type C**: granular (gravel, sand), cohesive with UCS < 0.5 tsf, or
     submerged soil that seeps water. Slope: 1.5H:1V (34deg).
   Note: if groundwater is present, the soil is reclassified as Type C.
2. For sloped systems, verify the maximum slope angle for the soil type.
3. For shoring systems (trench boxes, hydraulic shoring, timber shoring):
   - Check against OSHA's tabulated data (Appendix B/C/D of Subpart P).
   - Verify waler spacing, cross-bracing capacity, and trench box dimensions.
   - Calculate the lateral earth pressure on the shoring:
     `sigma = Ka * gamma * H` (for active condition, Type B/C)
     `Ka = tan^2(45deg - phi/2)` (Rankine active coefficient)
     Or use the OSHA-equivalent pressure: Type B = 25 * H (psf), Type C = 45 * H (psf)
   - For cohesive soils (Type A): `sigma = 0.5 * gamma * H` (total stress, short-term)
4. Check the groundwater elevation: if groundwater is above the excavation bottom,
   dewatering is required, and the soil may be reclassified as Type C.

**Worked example** (shoring earth pressure):
```
Type B soil, gamma = 110 pcf, H = 12 ft excavation
OSHA Type B pressure = 25 * H = 25 * 12 = 300 psf at bottom
Or via Rankine: phi = 28deg -> Ka = tan^2(45 - 14) = tan^2(31deg) = 0.361
sigma = 0.361 * 110 * 12 = 477 psf (Rankine)
Use the more conservative value and verify the shoring member capacity against it.
```

## Compaction acceptance

1. Determine the required relative compaction from the specification:
   - Structural fill: typically 95% of standard Proctor maximum dry density
   - Landscape areas: typically 90%
   - Under pavements: 95% of modified Proctor (ASTM D1557) — verify which Proctor.
   Do NOT confuse standard Proctor (ASTM D698) with modified Proctor (ASTM D1557).
2. Read the Proctor test results (laboratory): maximum dry density (gamma_d_max),
   optimum moisture content (OMC).
3. Read the field density test results (nuclear gauge or sand cone): dry density
   (gamma_d_field) and moisture content for each test location and depth.
4. Calculate the relative compaction:
   `RC = (gamma_d_field / gamma_d_max) * 100%`
5. Check each test against the requirement. If any test fails:
   - Identify the failing area (station/offset or coordinate).
   - Recommend remediation: recompact and retest, or remove and replace.
   - Verify whether the moisture content was within the specified range
     (typically OMC +/- 2% for clay, OMC +/- 3% for granular — verify from the spec).

## Foundation strategy (spread footings vs. aggregate piers)

1. For each building pad, evaluate:
   - Soil bearing capacity (from the geotechnical report)
   - Expected settlement (immediate + consolidation)
   - Structural loads (from the structural calculations or load schedule)
   - Cost comparison (from the project's unit costs — do NOT assume market rates)
2. If bearing capacity is adequate and settlement is within limits:
   spread footings are feasible and typically cheaper.
3. If bearing capacity is marginal or settlement exceeds limits:
   consider aggregate piers (stone columns), which improve the soil modulus
   and reduce settlement. Aggregate piers increase the composite stiffness and
   reduce stress on the native soil.
   - Pier capacity: check the lateral confinement (passive resistance of the
     surrounding soil) and the pier modulus ratio.
   - Settlement reduction: typically 30-50% compared to untreated soil.
4. Present the design basis, schedule, and constraint register as specified:
   - Design basis: which foundation type for each pad, with justification.
   - Schedule: installation sequence and duration.
   - Constraint register: all constraints (geotechnical, structural, cost, schedule).

## Common failure modes (verify before delivering)

- Using assumed soil properties instead of the values in the geotechnical borings.
- Confusing allowable bearing capacity with ultimate bearing capacity (the FS is
  applied to the ultimate, not the other way around).
- Missing a construction sequence step that affects earlier stages.
- Not checking the groundwater elevation for excavation/shoring tasks.
- Using the wrong Proctor test type (standard vs. modified) — check the spec.
- Ignoring the consolidation settlement when the task asks for "long-term"
  settlement (it may take months to years for clay).
- Using assumed unit costs instead of the project's provided costs for estimates.
- For earthwork: not verifying cut/fill volumes against the topographic data.
- For site layout: not checking the approval document's binding requirements
  (setbacks, easements, utility clearances) against the proposed layout.
