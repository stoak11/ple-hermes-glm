# ASHRAE 90.1 / 62.1 Reference Sheet (Synthetic)

Derived from DOE Building Energy Codes (10 CFR 433/434) and the International
Energy Conservation Code (IECC), which are publicly available and closely track
ASHRAE 90.1 requirements. Verify exact values against the project's reference
files if available.

## ASHRAE 90.1 — Energy Efficiency

### Climate zones (ASHRAE 90.1 Table B-4, from IECC)

| Zone | Description               | Representative cities |
|------|---------------------------|----------------------|
| 1A   | Very hot-humid             | Miami, Honolulu |
| 2A   | Hot-humid                  | Houston, Tampa |
| 3A   | Warm-humid                 | Atlanta, Memphis |
| 3C   | Warm-marine                | San Francisco |
| 4A   | Mixed-humid                | Baltimore, Nashville |
| 4B   | Mixed-dry                  | Albuquerque |
| 4C   | Mixed-marine              | Seattle, Portland |
| 5A   | Cool-humid                 | Chicago, Detroit |
| 5B   | Cool-dry                    | Boise |
| 5C   | Cool-marine                | Salem |
| 6A   | Cold-humid                 | Minneapolis, Buffalo |
| 6B   | Cold-dry                    | Helena |
| 7    | Very cold                  | Duluth, Fargo |
| 8    | Subarctic                  | Fairbanks |

### Envelope requirements (representative, verify from the project)

| Zone | Roof U-factor | Wall U-factor | Floor U-factor |
|------|--------------|---------------|----------------|
| 2    | 0.039        | 0.084         | 0.077 |
| 4    | 0.032        | 0.064         | 0.055 |
| 5    | 0.032        | 0.055         | 0.050 |
| 6    | 0.032        | 0.047         | 0.045 |

(Values are maximum U-factors [Btu/(hr-sqft-F)]; lower is better.)
Verify the exact U-factor from the project specification or ASHRAE 90.1 Table 5.5.

### HVAC efficiency (representative)

| Equipment type        | Minimum efficiency | Standard |
|----------------------|-------------------|----------|
| Air conditioner (<65k Btu) | 13.0 SEER | DOE |
| Air conditioner (>=65k Btu) | 11.0 EER (3-phase) | ASHRAE |
| Gas furnace (<225k Btu) | 80% AFUE | DOE |
| Gas furnace (>=225k Btu) | 81% Et | ASHRAE |
| Chiller (screw, <150 ton) | 0.78 kW/ton | ASHRAE |
| Cooling tower | 0.05 kW/ton (minimum efficiency) | ASHRAE |
| Boiler (hot water) | 80% Et (minimum) | ASHRAE |

Verify from the project specification for the exact climate zone and equipment type.

### Economizer requirements
- Cooling economizer required for cooling capacity > 33,000 Btu/h (Zone 1),
  > 24,000 Btu/h (Zones 2-5), or as specified by the project.
- Economizer high-limit thermostat: 55-75F dry-bulb (varies by zone).

## ASHRAE 62.1 — Ventilation

### Ventilation rate procedure (VRP)

```
Vbz = Rp * Pz + Ra * Az     (ASHRAE 62.1 Eq. 6.2.1)
```
- Vbz: breathing zone outdoor airflow (cfm)
- Rp: outdoor airflow rate per person (cfm/person)
- Ra: outdoor airflow rate per unit floor area (cfm/sqft)
- Pz: number of people in the zone
- Az: floor area of the zone (sqft)

### Representative Rp and Ra values (ASHRAE 62.1 Table 6.2.2.1)

| Occupancy category     | Rp (cfm/p) | Ra (cfm/sqft) |
|------------------------|-----------|---------------|
| Office space           | 5.0       | 0.06 |
| Conference/meeting     | 5.0       | 0.06 |
| Classroom (age 9+)     | 10.0      | 0.12 |
| Corridor               | 0         | 0.06 |
| Dining                 | 7.5       | 0.18 |
| Retail                 | 7.5       | 0.12 |
| Data center            | 0         | 0.06 |
| Kitchen                | 7.5       | 0.18 |

### System ventilation efficiency
```
Vou = Vbz / Ez           (for single-zone systems, Ez = 1.0)
Vot = Vou * (1 + Rs)     (for 100% outdoor air systems)
```
For multi-zone systems, calculate the system ventilation efficiency Ev:
```
Ev = min(1.0, sum(Vbz) / sum(Vpz * Ds))   (ASHRAE 62.1 Eq. 6.2.5)
Vot = sum(Vou) / Ev
```

## Cooling load calculation methods

### CLTD/CLF method (simplified)
```
Q = U * A * CLTD                (conduction, Btu/hr)
Q = q_solar * A * CLF * SC      (solar, Btu/hr)
Q = q_internal * CLF            (internal loads, Btu/hr)
```
- U: overall heat transfer coefficient
- A: area
- CLTD: cooling load temperature difference (from tables, varies by month/hour/orientation)
- CLF: cooling load factor (from tables, varies by construction type)

### Design conditions
- Use the project's specified design dry-bulb and wet-bulb temperatures.
- Do NOT assume standard values — the project files contain the site-specific
  design day data.
- Common design conditions: 0.4% or 1% exceedance (ASHRAE design conditions).
