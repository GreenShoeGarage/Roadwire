# ROADWIRE Architecture

ROADWIRE is intentionally transport-neutral. All incoming observations are normalized before analysis so the analysis/evidence layers do not depend on USB, BLE, WebSocket, replay, or simulator specifics.

```text
Transport
  ├─ Web Serial / SLCAN
  ├─ Web Bluetooth
  ├─ ROADWIRE Gateway / WebSocket
  ├─ Replay / import
  └─ Simulator
        ↓
Normalized CAN / CAN-FD frame model
        ↓
Capture + message statistics + decoding
        ↓
Signal / DBC / correlation / behavior analysis
        ↓
Evidence + hypotheses + baselines + findings
        ↓
Reports + Vehicle Knowledge Package
```

## Browser application

`index.html` contains the complete local browser application, including CSS and JavaScript. This is deliberate: ROADWIRE can be copied to a static host or used locally without a JavaScript build chain.

## Persistence

ROADWIRE stores project configuration and chunked capture data locally using browser storage. Large capture bodies are kept separate from compact project metadata where possible. Exported `.roadwire` files provide a portable knowledge-package representation.

## Gateway

The `gateway/` directory contains the ROADWIRE Gateway protocol and reference implementations for ESP32 and Linux/SocketCAN. Gateways normalize hardware access into the browser-facing protocol without requiring ROADWIRE cloud infrastructure.

## Safety

Transport and analysis are separated from transmission capability. The browser application does not include a normal physical `FRAME_TX` call path. Virtual replay remains internal to the analysis engine.
