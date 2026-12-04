# Mechanical Engineering Addendum

Typical codes: ASHRAE (HVAC), ASME (pressure vessels), NFPA 13/15 (sprinklers),
SMACNA (ductwork), SMACNA HVAC guidelines.

Key checks before delivering:
- MEP routing: route pipes and ducts to avoid clashes with structural elements.
  If a clash detection script is provided in the project, run it on your solution.
- Cooling load: use the project's climate data (dry-bulb, wet-bulb, design day).
  Do not assume indoor design conditions — find them in the specifications.
- Life-cycle cost: use the project's energy cost and discount rate, not assumed values.
  Compute present worth over the study period specified in the task.
- Fire resistance / convergence: if simulating, verify mesh independence by
  checking the project's convergence criteria. Report residual norms.
- Equipment equivalency: compare capacity, efficiency, and physical dimensions
  against the original equipment schedule in the project files.

Common failure modes:
- Routing a pipe or duct through a structural beam (clash).
- Using default weather data instead of the project's specified climate file.
- Not verifying that a cooling-tower cost study uses the project's utility rate.
- Missing the mesh resolution study when the task asks for convergence validation.
