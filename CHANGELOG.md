# Changelog

## v6.5.5 — Fix Connect profile selectors

- Fixed BLE Connect dropdown showing only `— manual —`.
- Fixed USB selector still rendering only project-created profiles.
- Added the missing Wi-Fi/WebSocket profile selector to Connect.
- Added built-in profiles directly to initial HTML as an initialization fallback.
- Fixed transport auto-selection to use the actual `ws` transport value.
- Fixed `syncTransportFields()` so built-in auto-selection actually runs.
- Made USB serial connection resolve built-in profiles as well as custom profiles.
- Made built-in USB and Gateway profiles read-only templates with COPY actions.
- Kept UUID/URL/protocol low-level fields hidden in Easy Mode.



## v6.5.4 — Easy Mode profile visibility

- Fixed Connect screen so all built-in USB, BLE, and Wi-Fi/WebSocket profiles are visible in Easy Mode.
- Kept low-level serial, UUID, framing, and driver settings hidden in Easy Mode.
- Added automatic built-in profile selection when switching transports with no profile selected.
- Clarified Connect-screen labels for USB, BLE, and Wi-Fi profiles.



## v6.5.3 — Built-in USB and Wi-Fi profiles

- Added built-in CANable/CANable 2.0 SLCAN profile.
- Added built-in LAWICEL CANUSB / generic LAWICEL profile.
- Added built-in CANtact SLCAN profile.
- Added built-in generic USB CDC SLCAN profile.
- Added built-in ROADWIRE RWG/1.1, ESP32, Linux/SocketCAN, SLCAN-WebSocket and generic CAN-text WebSocket profiles.
- Built-in USB/Wi-Fi profiles are read-only templates and can be copied into editable custom profiles.
- No proprietary Wi-Fi OBD adapter is presented as transparent raw CAN without protocol evidence.



## v6.5.2 — Built-in BLE transport profiles

- Added built-in Nordic / ESP32 Nordic UART Service (NUS) profile.
- Added built-in Microchip Transparent UART profile.
- Added built-in HM-10 / BT05 FFE0/FFE1 UART profile.
- Built-in profiles are read-only and can be copied into editable project profiles.
- BLE profile selection and Connection Doctor now resolve both built-in and custom profiles.
- No BLE CAN transmission path was added.



## v6.5.1 — UI/UX cleanup

- Reduced Easy Mode to `CONNECT → LIVE DATA → CHART`.
- Moved recording, decoding, diagnostics, evidence, project administration, and advanced analysis behind Advanced Mode.
- Simplified Connect and Live Data controls for routine field use.
- Added a dedicated Easy Mode Chart workspace while preserving raw-byte plotting from Live Data.
- Streamlined mobile navigation to the same three Easy Mode destinations.
- Returning from Advanced to Easy exits hidden workspaces safely without changing project data.



ROADWIRE uses semantic product versions and an independently versioned project schema.

## 6.5.0

- Added DBC validation.
- Added DBC revision snapshots and revision comparison.
- Added DBC ↔ observed-traffic validation.
- Project schema 17.
- Repository baseline fixes storage serialization to persist schema 17 consistently.

## 6.0.0

- Added external instrumentation CSV import.
- Added oscilloscope/analog reference channels.
- Added GPS/IMU data fusion and lag/correlation analysis.

## 5.5.0

- Added message-family detection.
- Added redundant-signal detection.
- Added gateway transformation discovery.

## 5.0.0

- Added Vehicle State Model.
- Added virtual Session Playback.
- Added Vehicle Behavior Timeline.
- Added baseline-driven anomaly detection.

## 4.5.0

- Added Engineering Review Queue.
- Added Assumption Register.
- Added structured Project Audit Trail.

## 4.2.0

- Added Evidence Graph.
- Added Investigation Report Builder.

## 4.0.0

- Added Signal Library and revision control.
- Added Vehicle Knowledge Package (`.roadwire`).

## 3.5.0

- Expanded read-oriented OBD-II diagnostic intelligence.

## 3.0.0

- Added Pattern Classifier, Guided Signal Discovery, Encoding Solver, and counter/checksum identification.

## 2.5.0

- Added State Machine Discovery, Event Explorer, and Dependency Graph.

## 2.0.0

- Added Vehicle Network Map, ECU/Node Workbench, and CAN Activity Atlas.

## 1.6.3

- Added Test Laboratory and Dashboard Studio/Field Mode.

## 1.4.3

- Added CAN FD and multi-bus/multi-channel support.

## 1.2.3

- Added adapter-driver ecosystem and ROADWIRE Gateway reference implementations.

## 1.0.0

- Production milestone for the original CONNECT → OBSERVE → RECORD → IDENTIFY → DECODE → COMPARE → DIAGNOSE → DOCUMENT workflow.
