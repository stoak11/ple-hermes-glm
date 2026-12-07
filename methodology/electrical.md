# Electrical Engineering Methodology

Typical codes: NEC (NFPA 70), NESC (IEEE C2), IEEE 1547 (interconnection),
local utility interconnection rules, state-adopted electrical codes.

**Check `/app/knowledge/nec.md`** for ampacity tables and voltage drop equations if
the NEC is not in the project files. **Check `/app/knowledge/ieee-1547.md`** for
interconnection requirements if IEEE 1547 is not in the project files.

## Load calculations (NEC Article 220)

1. Determine the connected load for each branch circuit:
   - **General lighting**: `VA = area (sq ft) * 3 VA/sqft` (NEC 220.41, dwelling) or
     as specified for commercial (check the project's spec for VA/sqft).
   - **Receptacles**: 180 VA per receptacle for single-phase 15A/20A (NEC 220.14(I)),
     or as specified.
   - **Appliances**: nameplate rating (VA or W, note if continuous >= 3 hr).
   - **Motors**: use NEC Table 430.250 for FLC (full-load current), then:
     - Conductor: 125% of FLC (NEC 430.22)
     - Overcurrent: 250% of FLC for inverse-time breaker (NEC 430.52)
2. Apply demand factors (NEC Article 220):
   - **General lighting** (NEC Table 220.42, non-dwelling):
     - First 3000 VA at 100%
     - 3,001-120,000 VA at 35%
     - Over 120,000 VA at 25%
   - **Receptacles** (NEC 220.44): first 10,000 VA at 100%, remainder at 50%
   - **Motors** (NEC 220.50): sum all motor loads, add 25% of the largest motor
3. Distinguish continuous vs non-continuous loads:
   - Continuous (>= 3 hours): size at 125% (NEC 210.20(A))
   - Non-continuous: size at 100%
4. Calculate the service or feeder load:
   - Sum all branch circuit loads after demand factors.
   - Add the largest motor at 25% of FLC (NEC 220.60).
   - Compare against the service/feeder rating and conductor ampacity.

**Worked example** (service load calculation):
```
Office building, 15,000 sq ft
General lighting: 15,000 * 3 = 45,000 VA
  Demand: 3,000 * 1.0 + (45,000 - 3,000) * 0.35 = 3,000 + 14,700 = 17,700 VA
Receptacles: 50 * 180 = 9,000 VA (<= 10,000 -> 100% = 9,000 VA)
HVAC motor: 25 HP, 460V 3-phase, FLC = 34 A (NEC Table 430.250)
  Motor VA = 34 * 460 * sqrt(3) / 1000 = 27.1 kVA
  Largest motor: 34 * 0.25 = 8.5 A -> 8.5 * 460 * sqrt(3) / 1000 = 6.8 kVA
Total service load = 17,700 + 9,000 + 27,100 + 6,800 = 60,600 VA ~ 60.6 kVA
```

## Cable sizing (NEC ampacity)

1. Determine the load current:
   - 3-phase: `I = P / (V_LL * sqrt(3) * PF)`  (V_LL = line-to-line voltage, PF = power factor)
   - 1-phase: `I = P / (V * PF)`
   - For motors, use NEC Table 430.250 FLC, not the calculated current.
   - Continuous loads: multiply by 1.25.
2. Select the conductor size from the NEC ampacity table:
   - **Table 310.16**: copper, 60C / 75C / 90C insulation
   - **Table 310.17**: aluminum, 60C / 75C / 90C insulation
   - Match the insulation type: THHN/THWN = 90C rated, but use 75C ampacity
     for terminations per NEC 110.14(C) unless the equipment is marked for 90C.
   See `/app/knowledge/nec.md` for the full ampacity table.
3. Apply temperature correction (NEC Table 310.15(B)(1)):
   - For ambient > 30C: `Ca = sqrt((Tmax - Tamb) / (Tmax - 30))`
   - Example: 75C insulation at 40C ambient: `Ca = sqrt(35/45) = 0.882`
   - Example: 90C insulation at 40C ambient: `Ca = sqrt(50/60) = 0.913`
4. Apply conduit fill derating (NEC Table 310.15(C)(1)):
   - 1-3 current-carrying conductors: 100%
   - 4-6: 80%
   - 7-9: 70%
   - 10-20: 50%
   - 21-30: 45%
5. Check: `ampacity * Ca * Cfill >= load_current`  (* 1.25 for continuous loads)
   If not adequate, increase wire size and recheck.
6. Check voltage drop:
   - 1-phase: `VD = 2 * L * R * I`
   - 3-phase: `VD = sqrt(3) * L * R * I`
   - L = one-way cable length (ft), R = resistance (ohm/1000ft, NEC Ch. 9 Table 8)
   - Maximum: 3% branch circuit, 5% total feeder+branch (NEC 210.19, 215.2
     informational notes — not mandatory but industry standard).
7. Check the equipment grounding conductor size (NEC Table 250.122).

**Worked example** (cable sizing):
```
Load: 100 A, 480V 3-phase, 250 ft run, continuous
Conduit: 6 current-carrying conductors (2 3-phase circuits)
Ambient: 40C, insulation: THWN (75C copper)

1/0 AWG Cu, 75C ampacity = 150 A (NEC Table 310.16)
Temp correction (40C, 75C): Ca = sqrt(35/45) = 0.882
Conduit fill (6 conductors): Cfill = 0.80
Adjusted ampacity = 150 * 0.882 * 0.80 = 105.8 A
Continuous load: 100 * 1.25 = 125 A > 105.8 A -> NOT adequate

2/0 AWG Cu, 75C = 175 A -> 175 * 0.882 * 0.80 = 123.5 A -> still < 125 A
3/0 AWG Cu, 75C = 200 A -> 200 * 0.882 * 0.80 = 141 A > 125 A OK

Voltage drop: R (3/0 Cu) = 0.0967 ohm/1000ft (NEC Ch. 9, Table 8)
  VD = sqrt(3) * 0.250 * 0.0967 * 100 = 4.19 V
  VD% = 4.19 / 480 = 0.87% <= 3% OK
```

## Medium-voltage distribution (conveyance study)

1. Identify the circuits, their voltage (e.g., 13.8 kV), and their connected loads.
2. Calculate the demand and diversity factors for each circuit from the load schedule.
   `demand = connected_load * demand_factor * diversity_factor`
3. Size the MV conductors per NEC Article 328 or the project's specification:
   - MV cable (15 kV class): use NEC Table 310.73 or the manufacturer's ampacity.
   - Apply the same derating factors (temperature, conduit fill) as for LV.
4. Check short-circuit current and protective device coordination:
   - Calculate available fault current: `Isc = MVA_base / (sqrt(3) * V_LL)`
   - Check against the breaker/interrupting rating (e.g., 25 kA).
   - Verify coordination: upstream device must clear before downstream for all
     fault levels (use time-current curves if provided).
5. Estimate cost per circuit (use the project's unit costs, not assumed market rates).
   Include conductor, conduit, trench, terminations, and protective devices.
6. Present as a conveyance study workbook or report as specified by the task.

## Interconnection / permission to operate / energization

1. Read the utility's interconnection agreement and tariff in the project files.
2. Identify all interconnection requirements: studies, tests, approvals, fees.
3. For each requirement, determine whether it is satisfied:
   - **Yes**: document the evidence (test report, study, approval letter, inspection).
   - **No**: identify what remains, its expected completion date, and who is
     responsible for completing it.
4. For IEEE 1547 compliance (check `/app/knowledge/ieee-1547.md`):
   - Anti-islanding test results (must disconnect within 2 s)
   - Power quality: voltage +/- 5%, frequency 59.5-60.5 Hz, THD <= 5%
   - Protective relay settings and coordination study
   - Power factor: >= 0.85 for systems >= 20 kW
   - Reconnection delay: 5 min after grid returns to normal
5. For the response/memo:
   - Address whether permission to operate / energization can be granted on the
     requested date.
   - If not, list the outstanding items and their blocking status.
   - Open a work package (or tracking item) for each outstanding requirement.
   - Present as a formal memo or tracking document as specified.

## Division 26 specifications

1. Read the coordinated design package for the facility's electrical systems.
2. Write Division 26 specifications covering:
   - 26 00 00: General electrical requirements
   - 26 05 00: Common work results (conduit, boxes, supports)
   - 26 05 19: Low-voltage electrical power conductors and cables
   - 26 05 26: Grounding and bonding
   - 26 05 29: Support and identification
   - 26 05 33: Raceways and boxes for electrical systems
   - 26 05 53: Identification for electrical systems
   - 26 24 16: Panelboards
   - 26 27 26: Wiring devices
   - 26 28 16: Enclosed switches and circuit breakers
3. Match the specification format to the project (CSI MasterFormat 2020 or as specified).
4. Include references to the correct code editions (NEC, NESC, IEEE, NFPA).
5. For each section, specify materials, installation requirements, and testing.

## Common failure modes (verify before delivering)

- Using the wrong NEC ampacity table for the conductor/insulation combination.
  Verify: copper or aluminum, 60C/75C/90C insulation, and the correct table.
- Mixing line-to-line and line-to-neutral voltages without dividing by sqrt(3) or
  multiplying by sqrt(3) for power calculations.
- Missing a review comment in the response letter (address every comment
  individually, with a disposition for each).
- Confusing kW and kVA (power factor: kW = kVA * PF, kVA = kW / PF).
- Not applying the 125% factor for continuous loads (NEC 210.20(A)).
- Forgetting temperature or conduit fill derating in ampacity calculations.
- Using assumed costs instead of the project's unit costs for cost estimates.
- For device takeoff: missing a device type or miscounting quantities from the
  drawing set. Verify the takeoff against every sheet in the drawing set.
- For permission-to-operate memos: not stating the exact blocking items and
  their expected resolution dates.
