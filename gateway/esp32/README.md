# ESP32 ROADWIRE Gateway

Reference receive-only ROADWIRE Gateway for ESP32-class boards with the TWAI controller and an external CAN transceiver.

## Dependencies

- ESP32 Arduino core
- `arduinoWebSockets` (`WebSocketsServer.h`)

## Wiring

The sketch defaults to:

- CAN TX controller pin: GPIO 5
- CAN RX controller pin: GPIO 4

Those GPIOs connect to a suitable CAN transceiver, not directly to CAN-H / CAN-L.

Change the pin constants for your board.

## Passive behavior

The sketch installs TWAI with `TWAI_MODE_LISTEN_ONLY` and a zero-length transmit queue. `FRAME_TX` requests are rejected with `TX_LOCKED`.

## Network

The default sketch creates:

- SSID: `ROADWIRE-GATEWAY`
- password: `roadwire-local`
- WebSocket: `ws://192.168.4.1:8765`

Change the password before field use.

In ROADWIRE select:

1. Wi-Fi / WebSocket / ROADWIRE Gateway
2. `ROADWIRE Gateway v1`
3. `ws://192.168.4.1:8765`
4. the desired CAN bitrate
5. CONNECT

ROADWIRE performs the RWG/1.0 handshake and will refuse a gateway that says listen-only is unavailable.
