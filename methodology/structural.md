# Structural Engineering Methodology

Typical codes: ASCE 7 (loads), AISC 360-22 (steel, open/bundlable), ACI 318-19
(concrete), AISI S100 (cold-formed steel), SDI SD-2022 (steel deck, open),
NDS (wood), IBC (building code).

**Check `/app/knowledge/asce-7.md`** for load equations if ASCE 7 is not in the
project files. **Check `/app/knowledge/aci-318.md`** for concrete equations.

## Wind load procedure (ASCE 7)

1. Determine the basic wind speed V (mph) from the project's wind speed map or the
   ASCE 7 Hazard Tool URL if provided.
2. Determine the exposure category (B, C, or D) from the project's site description.
   - B: urban/suburban with numerous obstructions
   - C: open terrain with scattered obstructions (most common)
   - D: flat unobstructed terrain, water surfaces
3. Calculate the velocity pressure at height z:
   `qz = 0.00256 * Kz * Kzt * Kd * V^2`  (psf, ASCE 7-22 Eq. 26.10-1)
   - Kz: velocity pressure exposure coefficient (Table 26.10-1, varies by z and exposure)
     Exposure C, z=15ft: Kz=0.85; z=30ft: Kz=1.03; z=40ft: Kz=1.16
   - Kzt: topographic factor (1.0 for flat terrain, calculate for hills/escarpments)
   - Kd: wind directionality factor (0.85 for buildings)
   - V: basic wind speed (mph)
   Eurocode EN 1991-1-4 equivalent: qp(z) = ce(z) * qb (same physics, different form)
4. Determine the gust effect factor G (0.85 for rigid structures; calculate for flexible).
5. Calculate the external pressure coefficient Cp from the building geometry:
   - Walls: Cp = 0.8 (windward), -0.5 to -0.27 (leeward) — ASCE 7 Fig. 27.3-1
   - Roofs: Cp varies by roof angle and aspect ratio — ASCE 7 Fig. 27.4-1
   - Components & cladding: use Fig. 27.5-1 with the effective wind area.
   For internal pressure, add +/-0.18 (partially enclosed) or +/-0.55 (enclosed with
   dominant opening) — verify the building's enclosure classification.
6. Calculate the design wind pressure:
   `p = qz * G * Cp`  (for main wind-force-resisting systems, ASCE 7-22 Eq. 27.4-1)
   `p = qz * G * Cp + qz * GCpi`  (including internal pressure, if applicable)
7. Apply to the tributary area to get the wind force on each element.
   For components and cladding, use `p = qz * Gcp` where Gcp combines gust and
   pressure coefficient (Fig. 27.5-1), and use the effective wind area.

**Worked example** (wind on a 30-ft wall, Exposure C):
```
V = 115 mph, Exposure C, h = 30 ft
Kz = 1.03 (Table 26.10-1, h=30 ft, Exposure C)
Kzt = 1.0, Kd = 0.85, G = 0.85 (rigid)
qz = 0.00256 * 1.03 * 1.0 * 0.85 * 115^2 = 29.5 psf
Cp = 0.8 (windward wall)
p = 29.5 * 0.85 * 0.8 = 20.1 psf
Tributary area = 10 ft * 30 ft = 300 sq ft
Force = 20.1 * 300 / 1000 = 6.03 kip
```

## Seismic load procedure (ASCE 7)

1. Determine SDS and SD1 from the project's seismic maps or spectral values:
   - `SDS = 2/3 * Fa * Ss`  (ASCE 7-22 Eq. 11.4-3)
   - `SD1 = 2/3 * Fv * S1`  (ASCE 7-22 Eq. 11.4-4)
   - Fa, Fv: site coefficients from Site Class (ASCE 7 Tables 11.4-1, 11.4-2)
   - Ss, S1: mapped MCE spectral accelerations (from USGS or the project)
   Eurocode EN 1998-1 equivalent: design spectrum Sd(T) = ag * S * eta * ...
2. Determine the Site Class (A-F) from the geotechnical report (Vs, N-value, or PI).
3. Determine the Seismic Design Category (SDC) from SDS, SD1, and risk category
   (ASCE 7 Tables 11.6-1, 11.6-2).
4. Determine the response modification coefficient R from the structural system type
   (ASCE 7 Table 12.2-1). R changes by system:
   - R = 3: steel ordinary moment frame (OMF)
   - R = 4.5: intermediate moment frame (IMF)
   - R = 8: special moment frame (SMF)
   - R = 5: buckling-restrained brace frame (BRBF)
   - R = 6: eccentrically braced frame (EBF)
   Verify the correct R from the project's structural system description.
5. Calculate the seismic response coefficient:
   `Cs = SDS / (R / Ie)`  (ASCE 7-22 Eq. 12.8-1)
   - Cs need not exceed `SD1 / (R / Ie * T)`  (Eq. 12.8-2, for T <= Tl)
   - Cs shall not be less than `0.044 * SDS * Ie >= 0.01`  (Eq. 12.8-5)
   - For SDC E or F: Cs >= 0.5 * SD1 / (R / Ie)  (Eq. 12.8-6)
   - Ie: importance factor (1.0 for Risk II, 1.25 for Risk III, 1.5 for Risk IV)
6. Calculate the seismic base shear:
   `V = Cs * W`  (W = effective seismic weight: dead load + applicable portions of live)
7. Distribute the base shear vertically (ASCE 7 Eq. 12.8-11, 12.8-12):
   `Fx = Cvx * V` where `Cvx = wx * hx^k / sum(wi * hi^k)`
   - k = 1.0 for T <= 0.5s, k = 2.0 for T >= 2.5s, linear interpolation between
8. Distribute the floor force to the diaphragm and shear walls by tributary area.
   The diaphragm transfers lateral forces from the floor to the vertical elements
   (shear walls, braced frames). Check the diaphragm shear against its capacity.

**Worked example** (seismic base shear):
```
Ss = 1.5, S1 = 0.6, Site Class C -> Fa = 1.0, Fv = 1.0
SDS = 2/3 * 1.0 * 1.5 = 1.00
SD1 = 2/3 * 1.0 * 0.6 = 0.40
SDC = D, R = 5 (BRBF), Ie = 1.0 (Risk II)
Cs = 1.00 / (5/1.0) = 0.20
W = 5000 kip -> V = 0.20 * 5000 = 1000 kip
```

## Diaphragm design

- The diaphragm acts as a deep beam: it collects lateral forces and transfers them
  to the shear walls. The diaphragm shear is:
  `v = F / b`  (where F = total lateral force at the level, b = diaphragm width)
- The chord force (tension/compression at the diaphragm boundary):
  `T = M / d`  (where M = bending moment = F * L^2 / 8 for uniform load, d = depth)
- Check the diaphragm shear against the SDI diaphragm capacity tables (if in the project).
- Check the chord steel against AISC 360 (tension: phi * Fy * Ag; compression: check
  buckling and local buckling per AISC Ch. E).

## Roof deck design

1. Determine the roof dead load (deck self-weight + insulation + roofing) and live load
   (or snow load if applicable, from ASCE 7 Ch. 7).
2. Select the deck type and gage from the SDI catalog or the project's specification.
   Common types: 1.5" type B (wide rib), 1.5" type F (intermediate rib), 3" type N.
   Common gages: 22, 20, 18, 16 (lower number = thicker steel).
3. Check the deck's flexural capacity against the SDI published allowable uniform
   load for the selected gage and span.
4. Check the deck's diaphragm capacity (shear stiffness and shear strength) from
   the SDI diaphragm tables for the selected gage and fastener pattern.
5. Specify the fastener pattern: weld spacing (e.g., 36/3 pattern = 36" span / 3 spots)
   or screw pattern, from the SDI published values.

## AISC 360-22 design checks (steel members)

For each steel member, check every applicable limit state:
1. **Flexural strength** (AISC Ch. F):
   - `Mn = Mp = Fy * Zx` for compact sections with adequate lateral bracing
   - `phi_b = 0.90` (LRFD), `Omega_b = 1.67` (ASD)
   - Check lateral-torsional buckling (LTB) if unbraced length > Lp
   - `Lp = 1.76 * ry * sqrt(E / Fy)` (AISC Eq. F2-5)
   - `Mn` decreases linearly from Mp at Lp to 0.7*Fy*Sx at Lr (AISC Eq. F2-3)
2. **Shear strength** (AISC Ch. G):
   - `Vn = 0.6 * Fy * Aw * C1` for unstiffened webs (C1 = 1.0 if h/tw <= 2.24*sqrt(E/Fy))
   - `phi_v = 1.00` (LRFD) for most sections
3. **Axial compression** (AISC Ch. E):
   - `Pn = Fcr * Ag` (AISC Eq. E3-1)
   - `Fcr` from the column curve based on `KL/r` (slenderness):
     - If `KL/r <= 4.71*sqrt(E/Fy)`: `Fcr = 0.658^(Fy/Fe) * Fy` (Eq. E3-2)
     - Else: `Fcr = 0.877 * Fe` (Eq. E3-3)
   - `Fe = pi^2 * E / (KL/r)^2` (Euler buckling, Eq. E3-4)
   - `phi_c = 0.90` (LRFD)
4. **Combined forces** (AISC Ch. H):
   - For axial + bending (LRFD):
     `Pr/Pc + 8/9 * (Mrx/Mcx + Mry/Mcy) <= 1.0` (Eq. H1-1a, when Pr/Pc >= 0.2)
     `Pr/(2*Pc) + Mrx/Mcx + Mry/Mcy <= 1.0` (Eq. H1-1b, when Pr/Pc < 0.2)

## Load combinations (ASCE 7)

- **LRFD** (strength design):
  - `1.4D` (max dead)
  - `1.2D + 1.6L + 0.5(Lr or S or R)` (live + dead)
  - `1.2D + 1.0W + L + 0.5(Lr or S or R)` (wind)
  - `1.2D + 1.0E + L + 0.2S` (seismic)
  - `0.9D + 1.0W` (uplift / wind)
  - `0.9D + 1.0E` (uplift / seismic)
- **ASD** (allowable stress design):
  - `D`
  - `D + L`
  - `D + 0.6W`
  - `D + 0.7E`
  - `D + 0.75(L + 0.6W)`
  - `D + 0.75(L + 0.7E)`
  - `0.6D + 0.6W` (uplift)

## Common failure modes (verify before delivering)

- Mixing units between kip and kN within the same calculation chain.
- Using the wrong R value (it changes by system type — verify from the project).
- Applying ASD loads to an LRFD formula or vice versa.
- Forgetting to apply the Cp factor for components and cladding wind loads (use
  Fig. 27.5-1, not the MWFRS Cp).
- Using the wrong exposure category for wind (verify from the site description).
- Not tracing the full load path: slab -> diaphragm -> shear wall -> foundation.
- Using gross section properties instead of effective (reduced) section properties.
- For EOR review corrections: address every comment in order, with a disposition
  for each (resolved, not applicable, or deferred with justification).
