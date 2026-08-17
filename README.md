# ROADWIRE

**Vehicle CAN Bus Workbench · Vehicle Engineering Evidence Platform**  
**Current release: v6.5.1 · Project schema 17**

ROADWIRE is a local-first browser instrument for passive CAN/CAN-FD observation, capture, signal discovery, vehicle-network analysis, read-oriented OBD-II diagnostics, external-instrument correlation, and engineering evidence management.

> **Traffic becomes signals. Signals become evidence.**

The core workflow is:

**CONNECT → OBSERVE → RECORD → IDENTIFY → DECODE → COMPARE → DIAGNOSE → DOCUMENT**

## Why ROADWIRE

ROADWIRE is designed to sit between a conventional CAN monitor and a full engineering investigation notebook. It can begin with an unknown stream of frames and preserve the path from observation through decoded signal, hypothesis, experiment, evidence, baseline, finding, and report.

It is intentionally:

- local-first
- telemetry-free
- account-free
- passive/read-oriented by default
- transport-neutral
- evidence-driven
- usable as a no-build static web application

## Easy Mode

ROADWIRE opens in **Easy Mode** with a deliberately narrow three-step workflow:

**CONNECT → LIVE DATA → CHART**

Easy Mode keeps only the controls needed to connect/listen passively, inspect live traffic, filter messages, plot raw bytes, and chart existing decoded signals. Recording, signal definition, DBC, diagnostics, evidence, reports, project administration, gateway configuration, and advanced analysis remain available in **Advanced Mode**.

Switching from Advanced back to Easy while an Advanced-only workspace is open returns to **CONNECT** without changing project data.

## Major capabilities

- Classic CAN and CAN FD
- Multi-bus / multi-channel capture
- Web Serial / SLCAN adapter profiles
- Web Bluetooth profiles
- ROADWIRE Gateway over local WebSocket
- ESP32 and Linux/SocketCAN gateway references
- Live frame and CAN-ID analysis
- Byte/bit inspection and signal decoding
- Capture recording, event markers, timeline and virtual playback
- CHANGE differential analysis
- Correlation and guided signal discovery
- Pattern, counter, checksum, redundant-signal and gateway-transform analysis
- DBC import, authoring, validation, revisions and observed-traffic validation
- Vehicle network map, ECU/node hypotheses and activity atlas
- Vehicle state, behavior timeline and anomaly analysis
- Read-oriented OBD-II diagnostics and diagnostic baselines
- External instrumentation, oscilloscope, GPS and IMU reference fusion
- Signal Library with revision control
- Evidence Graph, assumptions, review queue and audit trail
- Investigation reports and portable `.roadwire` Vehicle Knowledge Packages

## Quick start

No compilation is required.

```bash
git clone <your-roadwire-repository-url>
cd ROADWIRE
python3 -m http.server 8000
```

Open `http://localhost:8000` in a compatible browser.

For hardware-free exploration, select the built-in **Simulator**.

Web Serial and Web Bluetooth support varies by browser/platform and may require a secure context.

## Repository layout

```text
ROADWIRE/
├── index.html                  # Complete browser application
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── package.json                # Validation/dev convenience only
├── scripts/
│   └── validate.mjs
├── docs/
│   ├── ARCHITECTURE.md
│   ├── BUILD_SPEC.md
│   ├── PROJECT_FORMAT.md
│   └── SAFETY_MODEL.md
├── gateway/
│   ├── PROTOCOL.md
│   ├── esp32/
│   └── linux/
└── .github/
    ├── workflows/validate.yml
    └── ISSUE_TEMPLATE/
```

## Validation

ROADWIRE has no browser build step, but repository validation checks the invariants that matter:

```bash
npm run validate
python3 -m py_compile gateway/linux/roadwire_gateway.py
python3 -m py_compile gateway/linux/roadwire_gateway_multi.py
```

CI runs the same checks on pushes and pull requests.

The validator catches, among other things:

- application/version drift
- stale project-schema markers
- duplicate static DOM IDs
- external JS/CSS dependencies
- JavaScript syntax errors
- accidental physical `FRAME_TX` call paths

## ROADWIRE Gateway

The browser cannot directly use every CAN interface. ROADWIRE therefore defines a local gateway protocol for translating hardware access into a normalized WebSocket stream.

See:

- [`gateway/PROTOCOL.md`](gateway/PROTOCOL.md)
- [`gateway/esp32/README.md`](gateway/esp32/README.md)
- [`gateway/linux/README.md`](gateway/linux/README.md)

The reference gateways preserve ROADWIRE's observation-first model.

## Project and knowledge-package format

Current project schema: **17**.

ROADWIRE can export a portable `.roadwire` Vehicle Knowledge Package containing project state, captures, DBC information, evidence, diagnostics, signal revisions, topology, experiments, external instrumentation and audit history.

See [`docs/PROJECT_FORMAT.md`](docs/PROJECT_FORMAT.md).

## Privacy and safety

Vehicle captures, VINs, diagnostic data, DBC files and network topology can be sensitive. ROADWIRE keeps project analysis local unless the user explicitly exports or shares data.

The normal browser application does not provide an arbitrary physical CAN-transmission path. Virtual replay stays inside the analysis engine.

See [`docs/SAFETY_MODEL.md`](docs/SAFETY_MODEL.md) and [`SECURITY.md`](SECURITY.md).

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Keep changes local-first, evidence-oriented, and passive/read-oriented by default.

## Build specification

The original product specification is retained at [`docs/BUILD_SPEC.md`](docs/BUILD_SPEC.md).

## License

No open-source license has been selected for this repository yet. Until one is added, normal copyright restrictions apply.
