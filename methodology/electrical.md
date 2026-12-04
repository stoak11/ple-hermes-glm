# Electrical Engineering Addendum

Typical codes: NEC (NFPA 70), NESC, IEEE standards, local utility rules.

Key checks before delivering:
- Load calculations: verify connected load vs demand load, and apply the correct
  demand factor from the referenced standard (NEC Article 220 or project specification).
- Cable sizing: ampacity from the correct table for the conductor type and insulation
  rating. Apply temperature correction and conduit fill derating if applicable.
- Short circuit calculations: verify the available fault current at the point of study.
- Review responses: address every comment from the reviewer's letter individually.
- Permission-to-operate and energization: verify all interconnection requirements
  are met per the utility's interconnection agreement (in the project files).

Common failure modes:
- Using the wrong NEC ampacity table for the conductor/insulation combination.
- Mixing line-to-line and line-to-neutral voltages without dividing by √3 or vice versa.
- Missing a review comment in the response letter.
- Confusing kW and kVA (power factor) in load calculations.
