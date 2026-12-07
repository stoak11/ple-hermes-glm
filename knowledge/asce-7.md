# ASCE 7-22 Reference Sheet (Synthetic)

Derived from Eurocode EN 1991-1-4 (wind), EN 1991-1-3 (snow), and EN 1998-1 (seismic),
cross-referenced with publicly-available ASCE 7 summaries and the ASCE 7 Hazard Tool.
These equations represent the standard physics — verify the exact coefficients against
the project's reference files if available.

## Wind loads (ASCE 7 Ch. 26-27)

### Velocity pressure
```
qz = 0.00256 * Kz * Kzt * Kd * V^2    (psf, ASCE 7-22 Eq. 26.10-1)
```
- V: basic wind speed (mph, 3-second gust at 33 ft, Exposure C)
- Kz: velocity pressure exposure coefficient
  Exposure B, z=30ft: Kz=0.62; z=40ft: Kz=0.70
  Exposure C, z=15ft: Kz=0.85; z=30ft: Kz=1.03; z=40ft: Kz=1.16
  Exposure D, z=15ft: Kz=1.02; z=30ft: Kz=1.25
- Kzt: topographic factor (1.0 for flat terrain)
- Kd: wind directionality factor (0.85 for buildings)

Eurocode EN 1991-1-4 equivalent: qp(z) = ce(z) * qb, where qb = 0.5 * rho * vb^2

### Design wind pressure (MWFRS)
```
p = qz * G * Cp + qi * GCpi    (ASCE 7-22 Eq. 27.4-1)
```
- G: gust effect factor (0.85 for rigid structures)
- Cp: external pressure coefficient (Fig. 27.3-1 for walls, 27.4-1 for roofs)
  Walls: Cp = +0.8 (windward), -0.3 to -0.5 (leeward)
  Roofs (flat): Cp = -0.9 (windward edge), -0.5 (interior), -0.3 (leeward)
- GCpi: internal pressure coefficient (+/- 0.18 for partially enclosed, +/- 0.55 for
  enclosed with dominant opening, +/- 0.18 for enclosed)

### Components & cladding
```
p = qz * Gcp    (ASCE 7-22, Fig. 27.5-1)
```
- Gcp: combined gust-pressure coefficient (varies by effective wind area and zone)
- Use the positive and negative Gcp values and design for both.

## Seismic loads (ASCE 7 Ch. 11-12)

### Design response parameters
```
SDS = (2/3) * Fa * Ss     (ASCE 7-22 Eq. 11.4-3)
SD1 = (2/3) * Fv * S1      (ASCE 7-22 Eq. 11.4-4)
```
- Ss: MCE_R spectral acceleration (short period), from USGS or project
- S1: MCE_R spectral acceleration (1-second period), from USGS or project
- Fa: site coefficient (short period), from Site Class:
  Site Class A: Fa=0.8 (Ss=0.25) to 0.7 (Ss=1.5)
  Site Class B: Fa=1.0 (all Ss)
  Site Class C: Fa=1.2 (Ss=0.5) to 1.0 (Ss=2.0)
  Site Class D: Fa=1.6 (Ss=0.25) to 1.2 (Ss=1.0)
  Site Class E: Fa=2.4 (Ss=0.1) to 1.3 (Ss=0.5)
- Fv: site coefficient (1-second period):
  Site Class A: Fv=0.8; B: Fv=1.0; C: Fv=1.7 to 1.5; D: Fv=2.4 to 1.8; E: Fv=3.5 to 2.8

Eurocode EN 1998-1 equivalent: Sd(T) = ag * S * eta * (1/T) * ...

### Seismic Design Category
Determine from SDS and SD1 (ASCE 7 Tables 11.6-1, 11.6-2) and Risk Category:
- SDC A: SDS < 0.167
- SDC B: 0.167 <= SDS < 0.33
- SDC C: 0.33 <= SDS < 0.50
- SDC D: 0.50 <= SDS (and SD1 >= 0.20), for Risk I-III
- SDC E: SDS >= 0.75, for Risk I-II
- SDC F: specific conditions (very high seismic, specific soil types)

### Seismic base shear
```
Cs = SDS / (R / Ie)                  (ASCE 7-22 Eq. 12.8-1)
Cs_max = SD1 / (R / Ie * T)          (Eq. 12.8-2, for T <= Tl)
Cs_min = max(0.044 * SDS * Ie, 0.01) (Eq. 12.8-5)
V = Cs * W                           (Eq. 12.8-1)
```
- R: response modification coefficient (Table 12.2-1)
  Bearing wall: R=1.25-2.0; Building frame: R=2.0-3.25
  Moment frame: R=3 (OMF), 4.5 (IMF), 8 (SMF)
  Braced frame: R=3.25 (OCBF), 6 (SCBF), 8 (EBF), 8 (BRBF)
- Ie: importance factor (1.0 Risk II, 1.25 Risk III, 1.5 Risk IV)
- W: effective seismic weight (dead + portions of live)
- T: fundamental period (approx 0.1 * N for moment frames, or calculate)

### Vertical distribution
```
Fx = Cvx * V
Cvx = wx * hx^k / sum(wi * hi^k)    (ASCE 7-22 Eq. 12.8-11, 12.8-12)
```
- k = 1.0 for T <= 0.5s, k = 2.0 for T >= 2.5s, linear interpolation between

## Snow loads (ASCE 7 Ch. 7)

```
pf = 0.7 * Ce * Ct * Is * pg        (ASCE 7-22 Eq. 7.2-1)
```
- pg: ground snow load (psf, from the project or ASCE 7 Fig. 7.1)
- Ce: exposure factor (1.0 for fully exposed, 1.1 partially, 1.2 sheltered)
- Ct: thermal factor (1.0 for heated, 1.1 unheated, 1.2 refrigerated)
- Is: importance factor (0.8 Risk I, 1.0 Risk II, 1.1 Risk III, 1.2 Risk IV)

## Load combinations

### LRFD
```
1.4D
1.2D + 1.6L + 0.5(Lr or S or R)
1.2D + 1.0W + L + 0.5(Lr or S or R)
1.2D + 1.0E + L + 0.2S
0.9D + 1.0W
0.9D + 1.0E
```

### ASD
```
D
D + L
D + 0.6W
D + 0.7E
D + 0.75(L + 0.6W)
D + 0.75(L + 0.7E)
0.6D + 0.6W
0.6D + 0.7E
```
