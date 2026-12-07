# Mechanical Engineering Methodology

Typical codes: ASHRAE 90.1 (energy), ASHRAE 62.1 (ventilation), NFPA 13 (sprinklers),
FDS / NIST SP 1019 (fire simulation, open/bundlable), SMACNA (ductwork),
ASME B31 (pressure piping), SMACNA HVAC guidelines.

**Check `/app/knowledge/ashrae.md`** for energy and ventilation equations if ASHRAE
standards are not in the project files. FDS / NIST SP 1019 should be in the project
files (open standard).

## MEP routing (clash-free)

1. Read the structural model (beams, columns, slab elevations, slab openings) from
   the project's IFC or drawing files. Extract beam locations and depths.
2. Read the MEP requirements: cable tray routes, busway paths, chilled-water piping,
   sprinkler head locations, and any other mechanical/electrical/plumbing systems.
3. Determine the routing constraints from the project specification:
   - Minimum clearance to structural elements (typically 150 mm or 6 inches)
   - Maximum cable tray fill ratio (per NEC 392, or as specified)
   - Minimum pipe slope for drainage (typically 1:100 for chilled water)
   - Sprinkler head locations (fixed, cannot be moved)
   - Cross-aisle clearance requirements
4. Write a Python script (`solution.py`) that:
   - Loads the structural model (IFC or the project's format)
   - Defines the MEP routing paths as 3D coordinates or geometric primitives
   - Checks each path segment against structural elements for clashes
   - Generates the output model in the required format (IFC, or the project's
     expected solution format)
   - Run the script: `python3 solution.py` and verify it executes without errors.
5. Run the project's clash detection script if provided:
   `python3 <clash_script.py> <your_solution>` — fix any clashes and re-run.
   If no clash script is provided, write your own:
   ```python
   # Clash check: for each MEP segment, check intersection with each beam
   for beam in beams:
       for segment in mep_segments:
           if bbox_intersect(segment, beam):
               print(f"CLASH: segment {segment} vs beam {beam}")
   ```
6. Iterate until zero clashes remain. Common clash causes:
   - Routing through a beam (change the elevation or offset)
   - Cable tray crossing a sprinkler head (relocate the tray or add a vertical offset)
   - Chilled-water pipe too close to a structural element (add insulation clearance)
   - Cross-aisle routing where the grid is offset (use diagonal transitions)

**Worked example** (cable tray routing):
```
Structural grid: 6 m x 6 m bays, beams at 4.0 m elevation
Beam depth: 300 mm -> beam bottom at 4.0 - 0.3 = 3.7 m
Cable tray: 600 mm wide, route at 3.5 m elevation
Clearance: 3.7 - 3.5 = 200 mm > 150 mm minimum OK
Sprinkler heads: 104 total, at 3.6 m elevation on 3 m grid
Tray at 3.5 m is below sprinkler heads at 3.6 m -> check lateral clearance
If tray passes directly under a sprinkler head, offset by 300 mm or
raise the tray to 3.55 m (clearance to beam bottom = 150 mm, marginal)
Best: route tray between sprinkler grid lines, not directly under heads
```

## Fire simulation (FDS / NIST SP 1019)

### Convergence (FDS)

FDS (Fire Dynamics Simulator) uses an explicit finite-difference scheme. The CFL
(Courant-Friedrichs-Lewy) condition must be satisfied for numerical stability:
- `CFL = max(u, w) * dt / dx <= 1`  (for each grid cell and velocity component)
  where u, w = flow velocities, dt = time step, dx = grid spacing.
- FDS automatically adjusts dt to satisfy this, but if the solution diverges:
  1. Check the mesh resolution: is dx adequate for the fire diameter?
  2. Check boundary conditions: are the vents open/closed correctly?
  3. Check the mass and energy conservation in the FDS log:
     `grep "MASS CONSERVATION\|ENERGY" <fds_log>`
  4. Check the CFL number in the log:
     `grep "Time Step\|CFL" <fds_log>` — if CFL > 1, FDS should reduce dt.
  5. If the steady-state run does not converge:
     - Try reducing the time step (reduce DT in the input file).
     - Refine the mesh (reduce dx) in the region of high gradients.
     - Check the ventilation: ensure adequate openings for air and smoke.
     - Check for reversed flow at boundaries (sign of mass flux).
  6. Document the disposition: what was tried, what failed, what is recommended
     before a fourth run is attempted. Include residual values and convergence
     criteria from the project specification.

### Mesh resolution (LES / large-eddy simulation)

For LES, the mesh must resolve the energy-containing eddies. The characteristic
fire diameter is:
- `D* = (Q / (rho * cp * T_inf * sqrt(g)))^(2/5)`  (NIST SP 1019)
  where:
  - Q = heat release rate (kW)
  - rho = ambient air density (1.2 kg/m3)
  - cp = specific heat of air (1.0 kJ/kg-K)
  - T_inf = ambient temperature (293 K)
  - g = gravitational acceleration (9.81 m/s2)
- Recommended grid spacing: `4 * D* / dx <= 16`  ->  `dx <= D* / 16`  (NIST SP 1019)
  (i.e., the ratio D*/dx should be at least 4, with 16 being the NIST recommendation
  for resolving the fire plume.)
- Present the mesh resolution basis:
  1. State Q and calculate D*.
  2. State the recommended grid spacing: `dx_rec = D* / 16`.
  3. State the actual grid spacing used: `dx`.
  4. Calculate the resolution ratio: `D* / dx`.
  5. Confirm it meets the NIST SP 1019 recommendation (>= 4, ideally >= 16).
  6. If the ratio is too low, recommend mesh refinement and explain the trade-off.

**Worked example** (mesh resolution):
```
Q = 5,000 kW, rho = 1.2 kg/m3, cp = 1.0 kJ/kg-K, T_inf = 293 K, g = 9.81 m/s2
D* = (5000 / (1.2 * 1.0 * 293 * sqrt(9.81)))^(2/5)
D* = (5000 / 1038)^0.4 = 4.82^0.4 = 1.87 m
Recommended dx <= 1.87 / 16 = 0.117 m -> use 0.10 m grid
Resolution ratio = 1.87 / 0.10 = 18.7 >= 16 OK (meets NIST SP 1019)
```

## HVAC / cooling load

1. Read the project's climate data (dry-bulb, wet-bulb, design day conditions).
   Do NOT assume weather — use the project's specified climate file or design conditions.
2. Find the indoor design conditions in the specifications (dry-bulb, relative humidity).
   These are in the mechanical specification or the project's design basis.
3. Calculate the cooling load using the specified method:
   - If CLTD/CLF method: use the tables in the project or ASHRAE.
   - If RTS (Radiant Time Series): use the ASHRAE RTS procedure.
   - If heat balance: solve the energy balance for each zone.
   - If the project specifies a method, use that method — do not substitute.
4. Check the equipment schedule for the cooling tower/chiller capacity.
   Verify: `capacity >= calculated_load * safety_factor` (safety factor from the spec).

## Life-cycle cost analysis

1. Read the project's energy cost ($/kWh), discount rate, and study period.
   Do NOT assume market rates — use the project's values.
2. Calculate the present worth (PW) of each alternative's annual cost:
   `PW = sum(C_t / (1 + r)^t)` for t = 1 to N
   where C_t = annual cost in year t, r = discount rate, N = study period (years).
   If costs are constant: `PW = C_annual * [(1 - (1+r)^-N) / r]`  (uniform series PW).
3. Include all cost components:
   - Capital cost (initial purchase and installation)
   - Annual energy cost (electricity, gas, water)
   - Annual maintenance cost
   - Replacement cost (at year of replacement, discounted to PW)
   - Salvage value (negative cost at end of study period)
4. Compare alternatives on a net present cost (NPC) basis. The lowest NPC is the
   most cost-effective, but verify it meets all performance requirements.
5. Present as a cost workbook (spreadsheet) or report as specified by the task.

**Worked example** (life-cycle cost):
```
Alternative A: capital $50,000, annual energy $8,000, maintenance $1,000/yr
Alternative B: capital $80,000, annual energy $5,000, maintenance $1,000/yr
Study period: 20 years, discount rate: 5%
PW factor (A/P, 5%, 20) = (1 - 1.05^-20) / 0.05 = 12.46
Alt A NPC = 50,000 + (8,000 + 1,000) * 12.46 = 50,000 + 112,140 = $162,140
Alt B NPC = 80,000 + (5,000 + 1,000) * 12.46 = 80,000 + 74,760 = $154,760
Alt B is more cost-effective by $7,380 over 20 years.
```

## Cooling water flushing / passivation

1. Identify the system's pipe materials (stainless steel, carbon steel, copper),
   fluid chemistry (treated water, glycol), and flow requirements.
2. Determine the flushing velocity (typically >= 1.0 m/s for effective cleaning,
   or as specified in the project).
3. Calculate the flushing flow rate:
   `Q = V * A` where V = flushing velocity, A = pipe cross-sectional area.
   `A = pi * D^2 / 4` for circular pipe.
   Example: D = 100 mm -> A = pi * 0.1^2 / 4 = 0.00785 m2 -> Q = 1.0 * 0.00785 = 7.85 L/s.
4. Specify the passivation procedure:
   - Chemical treatment (e.g., sodium nitrite, or citric acid for stainless steel)
   - Concentration (mg/L, from the project spec or manufacturer recommendation)
   - Duration (typically 2-4 hours circulation, or as specified)
   - pH range (typically 9.5-10.5 for nitrite-based, or as specified)
   - Disposal requirements (per local environmental regulations in the project)
5. Present as a written plan with step-by-step procedures and acceptance criteria.

## Equipment equivalency

1. Read the original equipment schedule from the project files (capacity, efficiency,
   dimensions, electrical data, model number).
2. For the proposed replacement, compare every parameter:
   - Capacity (tons, kW, Btu/h, or GPM)
   - Efficiency (COP, EER, kW/ton, or SEER)
   - Physical dimensions (L x W x H) — must fit in the existing space
   - Electrical requirements (kW, FLA, MCA, voltage, phases)
   - Weight and connection sizes (pipe, duct, electrical)
3. Verify that the replacement meets or exceeds the original's performance in every
   parameter that matters for the task. If any parameter is lower, justify why it
   is acceptable (e.g., lower capacity but higher efficiency, net energy savings).

## Common failure modes (verify before delivering)

- Routing a pipe or duct through a structural beam (clash) — run the clash script.
- Using default weather data instead of the project's specified climate file.
- Not verifying that a cooling-tower cost study uses the project's utility rate.
- Missing the mesh resolution study (D* calculation) when the task asks for
  convergence or mesh validation.
- Not running the project's clash detection script before delivering a routing
  solution. If no script is provided, write and run your own.
- Failing to address all review comments in a review-response task.
- Not computing the CFL number or D* when asked for a convergence/mesh memo.
- For fire-solve convergence: not documenting what was tried and what is
  recommended before a fourth run (the task asks for a disposition).
- For equipment equivalency: not checking physical dimensions (may not fit).
- For life-cycle cost: using assumed energy costs instead of the project's values.
