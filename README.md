# ROADWIRE

**Vehicle CAN Bus Workbench · Vehicle Engineering Evidence Platform**  
**Current release: v6.5.5 · Project schema 17**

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

## v6.5.5 profile selector fix

The Connect screen now has independent, fully populated profile selectors for **USB**, **BLE**, and **Wi-Fi/WebSocket**. Built-ins are present directly in the HTML as a startup fallback and are also repopulated from the built-in catalogs after project initialization. This fixes the previous case where a selector could show only `— manual —`.

## Easy Mode profile visibility

The Connect screen now shows the full built-in profile selector for the active transport directly in Easy Mode:

- USB: CANable, LAWICEL CANUSB, CANtact, Generic USB CDC SLCAN
- BLE: Nordic/ESP32 NUS, Microchip Transparent UART, HM-10/BT05
- Wi-Fi/WebSocket: ROADWIRE RWG/1.1, ESP32 Gateway, Linux/SocketCAN Gateway, Generic SLCAN WebSocket, Generic CAN Text WebSocket

Low-level driver settings remain hidden until Advanced Mode.

## Built-in USB profiles

ROADWIRE includes read-only USB serial templates for:

- **CANable / CANable 2.0 SLCAN**
- **LAWICEL CANUSB / Generic LAWICEL**
- **CANtact SLCAN**
- **Generic USB CDC SLCAN**

These presets configure the browser serial path for passive LAWICEL/SLCAN-style operation. Native candleLight/SocketCAN devices should use the Linux ROADWIRE Gateway rather than being presented as direct browser-serial adapters.

## Built-in Wi-Fi / WebSocket profiles

ROADWIRE includes protocol-oriented WebSocket templates for:

- **ROADWIRE Gateway — RWG/1.1**
- **ROADWIRE ESP32 Gateway**
- **ROADWIRE Linux / SocketCAN Gateway**
- **Generic SLCAN over WebSocket**
- **Generic CAN Text WebSocket**

These profiles describe network protocol/framing and default endpoint patterns. They do not claim raw-CAN support for proprietary Wi-Fi OBD dongles.

## Built-in BLE profiles

ROADWIRE includes read-only BLE transport templates for:

- **Nordic / ESP32 NUS UART** — Nordic UART Service UUIDs, suitable for NUS-compatible BLE serial gateways.
- **Microchip Transparent UART** — the documented Microchip Transparent UART service used by RN4870/RN4871, BM70, RNBD-family and related modules.
- **HM-10 / BT05 FFE0 UART** — the common FFE0 service / FFE1 read-write-notify pattern used by HM-10-style modules and many clones.

These are **BLE transport profiles, not claims that a particular commercial dongle exposes raw CAN**. The attached firmware must still output ROADWIRE-compatible CAN text/SLCAN data. Clone firmware and vendor revisions can change UUIDs; verify the service/characteristic layout when a device does not connect.

Built-ins are always available, are not stored as project-custom profiles, and can be copied into an editable custom profile.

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
