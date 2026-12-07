# NEC (NFPA 70) Reference Sheet — Ampacity and Voltage Drop (Synthetic)

Derived from publicly-available ampacity data in open state electrical codes
(California Electrical Code, Minnesota State Electrical Code) and engineering
reference manuals. These values are standard for the listed conductor types.

## Ampacity tables (copper, NEC Table 310.16)

### 75C insulation (THWN, THWN-2, XHHW, USE-2)

| AWG | Ampacity (A) |
|-----|-------------|
| 14  | 20 (limited to 15A by 240.4(D)) |
| 12  | 25 (limited to 20A) |
| 10  | 35 (limited to 30A) |
| 8   | 50 |
| 6   | 65 |
| 4   | 85 |
| 3   | 100 |
| 2   | 115 |
| 1   | 130 |
| 1/0 | 150 |
| 2/0 | 175 |
| 3/0 | 200 |
| 4/0 | 230 |
| 250 | 255 |
| 300 | 285 |
| 350 | 310 |
| 500 | 380 |

### 90C insulation (THHN, THWN-2, XHHW-2)

| AWG | Ampacity (A) |
|-----|-------------|
| 14  | 25 |
| 12  | 30 |
| 10  | 40 |
| 8   | 55 |
| 6   | 75 |
| 4   | 95 |
| 3   | 110 |
| 2   | 130 |
| 1   | 145 |
| 1/0 | 170 |
| 2/0 | 195 |
| 3/0 | 225 |
| 4/0 | 260 |

Note: Use the 75C column for conductor terminations per NEC 110.14(C) unless
the equipment is specifically marked for 90C terminations. Use the 90C column
for derating calculations (temperature, conduit fill), but the final ampacity
must not exceed the 75C value for the termination.

## Temperature correction factors (NEC Table 310.15(B)(1))

| Ambient (C) | 60C | 75C | 90C |
|-------------|-----|-----|-----|
| 21-25       | 1.02 | 1.03 | 1.04 |
| 26-30       | 1.00 | 1.00 | 1.00 |
| 31-35       | 0.94 | 0.96 | 0.97 |
| 36-40       | 0.87 | 0.91 | 0.93 |
| 41-45       | 0.79 | 0.87 | 0.90 |
| 46-50       | 0.71 | 0.82 | 0.87 |

Formula: Ca = sqrt((Tmax - Tamb) / (Tmax - 30))

## Conduit fill adjustment (NEC Table 310.15(C)(1))

| Current-carrying conductors | Adjustment factor |
|---------------------------|------------------|
| 1-3                       | 1.00 (100%)      |
| 4-6                       | 0.80 (80%)       |
| 7-9                       | 0.70 (70%)       |
| 10-20                     | 0.50 (50%)       |
| 21-30                     | 0.45 (45%)       |
| 31-40                     | 0.40 (40%)       |

Note: Equipment grounding conductors and neutrals that carry only unbalanced
current do not count. Harmonic-neutral conductors do count.

## Conductor resistance (NEC Ch. 9, Table 8, copper)

| AWG | DC resistance (ohm/1000ft, 75C) |
|-----|-------------------------------|
| 14  | 3.07 |
| 12  | 1.93 |
| 10  | 1.21 |
| 8   | 0.762 |
| 6   | 0.491 |
| 4   | 0.308 |
| 2   | 0.194 |
| 1/0 | 0.122 |
| 2/0 | 0.0967 |
| 3/0 | 0.0766 |
| 4/0 | 0.0607 |

## Voltage drop

```
VD = 2 * L * R * I             (1-phase)
VD = sqrt(3) * L * R * I       (3-phase)
VD% = VD / V_nominal * 100
```
- L: one-way cable length (ft)
- R: conductor resistance (ohm/1000ft)
- I: load current (A)
- Maximum recommended: 3% branch circuit, 5% total (feeder + branch)

## Motor FLC (NEC Table 430.250, 3-phase, 460V)

| HP  | FLC (A) |
|-----|---------|
| 5   | 7.6 |
| 10  | 14 |
| 15  | 21 |
| 20  | 27 |
| 25  | 34 |
| 30  | 40 |
| 40  | 52 |
| 50  | 65 |
| 60  | 77 |
| 75  | 96 |
| 100 | 124 |

Motor conductor: 125% of FLC (NEC 430.22)
Motor overcurrent (inverse-time breaker): 250% of FLC (NEC 430.52)
Motor overcurrent (fuses): 300% of FLC

## Equipment grounding conductor (NEC Table 250.122)

| Breaker rating (A) | Copper EGC (AWG) |
|--------------------|-----------------|
| 15-20             | 12 |
| 30                | 10 |
| 60                | 8 |
| 100               | 8 |
| 200               | 6 |
| 400               | 3 |
| 600               | 1 |
| 800               | 1/0 |
| 1200              | 2/0 |
