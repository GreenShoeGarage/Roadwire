# ROADWIRE Safety Model

ROADWIRE is designed primarily for passive observation, engineering analysis, and legitimate vehicle diagnostics.

## Defaults

- Passive/read-only is the normal operating state.
- Arbitrary physical CAN transmission is not part of the normal browser application.
- Virtual replay feeds the analysis engine only.
- Diagnostic data is handled locally.
- Conclusions produced by statistical analysis remain hypotheses until supported by evidence.

## Out of scope

ROADWIRE is not intended to provide workflows specifically designed to bypass immobilizers or vehicle security, defeat access controls, alter odometers, defeat emissions controls, remotely compromise vehicles, or manipulate safety-critical systems.

## Bench development

Gateway and hardware work should prefer isolated bench networks, simulators, and development ECUs. Contributors should avoid making transmission an implicit consequence of opening a project, connecting hardware, importing a capture, or replaying data.
