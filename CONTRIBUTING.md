# Contributing to ROADWIRE

ROADWIRE is a local-first Vehicle CAN Bus Workbench and engineering evidence platform. Contributions should preserve three core properties:

1. **Observation before intervention.** Passive/read-only behavior remains the normal operating mode.
2. **Evidence before assertion.** Statistical or inferred relationships are hypotheses until supported by reproducible evidence.
3. **Local-first operation.** Do not add telemetry, mandatory accounts, or silent cloud upload paths.

## Development

No build step is required for the browser application. `index.html` is the deployable app.

Run a local server when testing hardware APIs or browser security-context behavior:

```bash
npm run serve
```

Then open `http://localhost:8000` in a compatible browser.

Run validation before submitting changes:

```bash
npm run validate
python3 -m py_compile gateway/linux/roadwire_gateway.py
python3 -m py_compile gateway/linux/roadwire_gateway_multi.py
```

> Note: the second command above should use `python3`; if your shell does not provide it, use your local Python 3 executable.

## Pull requests

Keep changes focused. Include the ROADWIRE version/schema impact, migration implications, and evidence for behavior changes. UI changes should include desktop and mobile checks.

Do not commit private vehicle captures, VINs, proprietary DBCs, or exported `.roadwire` knowledge packages.
