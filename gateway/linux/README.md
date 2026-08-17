# Linux / SocketCAN ROADWIRE Gateway

Reference RWG/1.0 gateway for Linux systems with SocketCAN.

## Requirements

- Python 3.11+
- `python-can` 4.6.x
- `websockets` 16.x
- `iproute2`
- an already configured SocketCAN interface

Install the Python packages:

```bash
python3 -m pip install -r requirements.txt
```

## Passive physical interface

ROADWIRE Gateway does not configure a physical CAN interface into an active mode. Before running it, configure the interface using your normal SocketCAN administration workflow with listen-only enabled.

Example conceptually:

```bash
sudo ip link set can0 down
sudo ip link set can0 type can bitrate 500000 listen-only on
sudo ip link set can0 up
```

Then verify the detailed link state before starting the gateway.

The gateway performs its own positive listen-only check and refuses a physical interface when it cannot verify listen-only state.

`vcan0` and other `vcan*` interfaces are accepted as simulation interfaces.

## Run

```bash
python3 roadwire_gateway.py --interface can0 --bitrate 500000 --host 0.0.0.0 --port 8765
```

Then in ROADWIRE use:

```text
Transport: Wi-Fi / WebSocket / ROADWIRE Gateway
Protocol:  ROADWIRE Gateway v1
URL:       ws://<linux-host>:8765
```

## TX boundary

This gateway never calls `bus.send()`. `FRAME_TX` is rejected with `TX_LOCKED`.
