# Structural Engineering Addendum

Typical codes: ASCE 7 (loads), AISC 360 (steel), ACI 318 (concrete),
AISI S100 (cold-formed steel), NDS (wood), IBC (building code).

Key checks before delivering:
- Seismic loads: confirm seismic design category, response modification coefficient R,
  and which analysis procedure applies (equivalent lateral force vs modal response spectrum).
- Wind loads: confirm wind speed, exposure category, and gust effect factor.
- Diaphragm forces follow tributary area logic — trace the load path from slab to shear wall.
- Connection checks: verify bolt shear, bearing, and tear-out against the referenced code.
- If revising drawings per review comments, address every comment in order.

Common failure modes:
- Mixing units between kip and kN within the same calculation chain.
- Using the wrong R value (it changes by system type).
- Applying ASD loads to an LRFD formula or vice versa.
