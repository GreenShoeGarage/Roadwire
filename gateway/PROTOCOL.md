# ROADWIRE Gateway Protocol 1.0 (RWG/1.0)

ROADWIRE Gateway is a local, receive-oriented bridge between a CAN interface and the browser application.

The v1.0 protocol is intentionally conservative:

- JSON text messages over WebSocket.
- One JSON object per WebSocket text message.
- `FRAME_RX` carries received CAN traffic toward ROADWIRE.
- ROADWIRE v1.2.3 does **not** issue `FRAME_TX`.
- Reference gateways reject `FRAME_TX` with `TX_LOCKED`.
- Physical interfaces must be placed in listen-only mode before `START` succeeds.

## Session sequence

1. Browser opens WebSocket.
2. Browser sends `HELLO`.
3. Gateway returns `CAPABILITIES`.
4. Browser sends `CONFIGURE` with `mode: "LISTEN_ONLY"`.
5. Browser sends `START`.
6. Gateway streams `FRAME_RX`.
7. Either endpoint may use `PING` / `PONG`.
8. Browser sends `STOP` before an orderly disconnect.

## Envelope

All control messages should contain:

```json
{
  "type": "HELLO",
  "protocol": "ROADWIRE_GATEWAY",
  "version": "1.0"
}
```

Unknown fields must be ignored to permit forward-compatible extension.

## HELLO

Browser to gateway:

```json
{
  "type": "HELLO",
  "protocol": "ROADWIRE_GATEWAY",
  "version": "1.0",
  "client": "ROADWIRE",
  "client_version": "1.2.3",
  "requested_mode": "LISTEN_ONLY"
}
```

## CAPABILITIES

Gateway to browser:

```json
{
  "type": "CAPABILITIES",
  "protocol": "ROADWIRE_GATEWAY",
  "protocol_version": "1.0",
  "name": "ESP32 ROADWIRE Gateway",
  "gateway_version": "1.0.0",
  "capabilities": {
    "classic_can": true,
    "can_fd": false,
    "listen_only": true,
    "frame_tx": false,
    "timestamping": "software",
    "channels": 1,
    "bitrates": [125000,250000,500000,800000,1000000]
  }
}
```

ROADWIRE refuses the versioned gateway path when `listen_only` is explicitly false.

## CONFIGURE

Browser to gateway:

```json
{
  "type": "CONFIGURE",
  "protocol": "ROADWIRE_GATEWAY",
  "version": "1.0",
  "channel": "CAN-A",
  "bitrate": 500000,
  "mode": "LISTEN_ONLY"
}
```

A gateway must reject modes other than `LISTEN_ONLY` for this protocol implementation.

## START / STOP

```json
{"type":"START","protocol":"ROADWIRE_GATEWAY","version":"1.0","mode":"LISTEN_ONLY"}
```

```json
{"type":"STOP","protocol":"ROADWIRE_GATEWAY","version":"1.0","reason":"client_disconnect"}
```

## FRAME_RX

Gateway to browser:

```json
{
  "type": "FRAME_RX",
  "protocol": "ROADWIRE_GATEWAY",
  "version": "1.0",
  "sequence": 12044,
  "timestamp": 985213.22,
  "wall": 1786941000000,
  "channel": "CAN-A",
  "can_id": 291,
  "extended": false,
  "remote": false,
  "fd": false,
  "bitrate_switch": false,
  "error_state_indicator": false,
  "dlc": 8,
  "data": [0,79,162,1,255,32,0,199]
}
```

`sequence` is monotonically increasing per gateway channel. ROADWIRE uses gaps to estimate dropped frames. `wall` is optional; gateways without a trustworthy epoch clock should omit it and ROADWIRE will use browser receipt time.

## STATUS

Example:

```json
{
  "type":"STATUS",
  "protocol":"ROADWIRE_GATEWAY",
  "version":"1.0",
  "state":"LISTENING",
  "channel":"CAN-A",
  "bitrate":500000,
  "rx_frames":125844,
  "errors":0
}
```

## PING / PONG

ROADWIRE sends:

```json
{"type":"PING","protocol":"ROADWIRE_GATEWAY","version":"1.0","sent_at":1786941000000}
```

Gateway responds:

```json
{"type":"PONG","protocol":"ROADWIRE_GATEWAY","version":"1.0","sent_at":1786941000000}
```

## ERROR

```json
{
  "type":"ERROR",
  "protocol":"ROADWIRE_GATEWAY",
  "version":"1.0",
  "code":"LISTEN_ONLY_REQUIRED",
  "message":"Gateway will not start a physical CAN interface outside listen-only mode."
}
```

Recommended error codes:

- `BAD_REQUEST`
- `UNSUPPORTED_VERSION`
- `UNSUPPORTED_BITRATE`
- `LISTEN_ONLY_REQUIRED`
- `CAN_INIT_FAILED`
- `CAN_NOT_READY`
- `TX_LOCKED`

## FRAME_TX

Reserved for a possible future explicitly gated bench protocol. It is not part of ROADWIRE v1.2.3 operation.

Reference gateway behavior:

```json
{
  "type":"ERROR",
  "code":"TX_LOCKED",
  "message":"FRAME_TX is disabled by this ROADWIRE Gateway build."
}
```
