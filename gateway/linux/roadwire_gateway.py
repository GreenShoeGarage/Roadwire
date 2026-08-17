#!/usr/bin/env python3
"""ROADWIRE Gateway 1.0 for Linux SocketCAN.

Receive-only reference implementation.

Dependencies:
    python-can >= 4.6
    websockets >= 16

The program never calls bus.send(). FRAME_TX is rejected.
For physical CAN interfaces, the interface must already be configured in
listen-only mode. vcan interfaces are accepted as simulation interfaces.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import time
import re
from dataclasses import dataclass, field
from typing import Any

import can
from websockets.asyncio.server import serve

PROTOCOL = "ROADWIRE_GATEWAY"
PROTOCOL_VERSION = "1.0"
GATEWAY_VERSION = "1.0.0"
SUPPORTED_BITRATES = [125000, 250000, 500000, 800000, 1000000]


def packet(kind: str, **fields: Any) -> str:
    return json.dumps({"type": kind, "protocol": PROTOCOL, "version": PROTOCOL_VERSION, **fields}, separators=(",", ":"))


def socketcan_details(channel: str) -> str:
    try:
        p = subprocess.run(
            ["ip", "-details", "link", "show", "dev", channel],
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        return p.stdout
    except Exception:
        return ""


def verify_passive_interface(channel: str) -> tuple[bool, str]:
    if channel.startswith("vcan"):
        return True, "virtual SocketCAN interface"
    details = socketcan_details(channel).lower()
    # iproute2 commonly renders controller mode as <LISTEN-ONLY> or the text
    # "listen-only" in the detailed CAN state. We require positive evidence.
    if "listen-only" in details or "listen_only" in details:
        return True, "SocketCAN reports listen-only"
    return False, (
        "listen-only could not be verified. Configure the physical interface "
        "in SocketCAN listen-only mode before starting the gateway."
    )


def configured_bitrate(channel: str) -> int | None:
    if channel.startswith("vcan"):
        return None
    details = socketcan_details(channel).lower()
    match = re.search(r"\bbitrate\s+(\d+)", details)
    return int(match.group(1)) if match else None


@dataclass
class State:
    channel: str
    bitrate: int
    label: str = "CAN-A"
    configured: bool = False
    listening: bool = False
    sequence: int = 0
    rx_frames: int = 0
    errors: int = 0
    bus: can.BusABC | None = None
    clients: set[Any] = field(default_factory=set)
    receiver_task: asyncio.Task | None = None


class Gateway:
    def __init__(self, channel: str, bitrate: int, name: str):
        self.state = State(channel=channel, bitrate=bitrate)
        self.name = name

    def capabilities(self) -> str:
        return packet(
            "CAPABILITIES",
            protocol_version=PROTOCOL_VERSION,
            name=self.name,
            gateway_version=GATEWAY_VERSION,
            capabilities={
                "classic_can": True,
                "can_fd": False,
                "listen_only": True,
                "frame_tx": False,
                "timestamping": "socketcan",
                "channels": 1,
                "bitrates": SUPPORTED_BITRATES,
                "interface": self.state.channel,
            },
        )

    def status(self, state: str) -> str:
        s = self.state
        return packet(
            "STATUS",
            state=state,
            channel=s.label,
            interface=s.channel,
            bitrate=s.bitrate,
            rx_frames=s.rx_frames,
            errors=s.errors,
        )

    async def send_error(self, ws, code: str, message: str) -> None:
        await ws.send(packet("ERROR", code=code, message=message))

    async def start_can(self) -> tuple[bool, str]:
        s = self.state
        ok, detail = verify_passive_interface(s.channel)
        if not ok:
            return False, detail
        if s.bus is None:
            try:
                s.bus = can.Bus(channel=s.channel, interface="socketcan")
            except Exception as exc:
                s.errors += 1
                return False, f"SocketCAN open failed: {exc}"
        s.listening = True
        if s.receiver_task is None or s.receiver_task.done():
            s.receiver_task = asyncio.create_task(self.receiver_loop())
        return True, detail

    async def stop_can(self) -> None:
        s = self.state
        s.listening = False
        if s.receiver_task:
            s.receiver_task.cancel()
            try:
                await s.receiver_task
            except asyncio.CancelledError:
                pass
            s.receiver_task = None
        if s.bus is not None:
            try:
                s.bus.shutdown()
            except Exception:
                pass
            s.bus = None

    async def receiver_loop(self) -> None:
        s = self.state
        try:
            while s.listening and s.bus is not None:
                msg = await asyncio.to_thread(s.bus.recv, 0.1)
                if msg is None:
                    continue
                s.rx_frames += 1
                payload = packet(
                    "FRAME_RX",
                    sequence=s.sequence,
                    timestamp=float(msg.timestamp) * 1000.0,
                    wall=int(time.time() * 1000),
                    channel=s.label,
                    can_id=int(msg.arbitration_id),
                    extended=bool(msg.is_extended_id),
                    remote=bool(msg.is_remote_frame),
                    fd=bool(getattr(msg, "is_fd", False)),
                    bitrate_switch=bool(getattr(msg, "bitrate_switch", False)),
                    error_state_indicator=bool(getattr(msg, "error_state_indicator", False)),
                    dlc=int(msg.dlc),
                    data=list(msg.data),
                )
                s.sequence += 1
                stale = []
                for ws in tuple(s.clients):
                    try:
                        await ws.send(payload)
                    except Exception:
                        stale.append(ws)
                for ws in stale:
                    s.clients.discard(ws)
        except asyncio.CancelledError:
            raise
        except Exception:
            s.errors += 1

    async def handle(self, ws) -> None:
        s = self.state
        s.clients.add(ws)
        try:
            async for raw in ws:
                try:
                    msg = json.loads(raw)
                except Exception:
                    await self.send_error(ws, "BAD_REQUEST", "Expected a JSON text object.")
                    continue

                kind = str(msg.get("type", "")).upper()

                if kind == "HELLO":
                    await ws.send(self.capabilities())

                elif kind == "CONFIGURE":
                    if msg.get("mode") != "LISTEN_ONLY":
                        await self.send_error(ws, "LISTEN_ONLY_REQUIRED", "Only LISTEN_ONLY mode is accepted.")
                        continue
                    bitrate = int(msg.get("bitrate", s.bitrate))
                    if bitrate not in SUPPORTED_BITRATES:
                        await self.send_error(ws, "UNSUPPORTED_BITRATE", "Unsupported classic CAN bitrate.")
                        continue
                    # SocketCAN bitrate is configured outside this process. For a
                    # physical interface, verify that the requested ROADWIRE session
                    # bitrate matches the kernel's current link configuration.
                    actual = configured_bitrate(s.channel)
                    if actual is not None and actual != bitrate:
                        await self.send_error(
                            ws,
                            "BITRATE_MISMATCH",
                            f"SocketCAN {s.channel} is configured for {actual} bit/s, not {bitrate} bit/s.",
                        )
                        continue
                    s.bitrate = bitrate
                    s.label = str(msg.get("channel", "CAN-A"))
                    s.configured = True
                    await ws.send(self.status("CONFIGURED"))

                elif kind == "START":
                    if msg.get("mode") != "LISTEN_ONLY":
                        await self.send_error(ws, "LISTEN_ONLY_REQUIRED", "START requires LISTEN_ONLY mode.")
                        continue
                    ok, detail = await self.start_can()
                    if not ok:
                        await self.send_error(ws, "CAN_INIT_FAILED", detail)
                    else:
                        await ws.send(self.status("LISTENING"))

                elif kind == "STOP":
                    await self.stop_can()
                    await ws.send(self.status("STOPPED"))

                elif kind == "PING":
                    await ws.send(packet("PONG", sent_at=msg.get("sent_at")))

                elif kind == "FRAME_TX":
                    await self.send_error(ws, "TX_LOCKED", "FRAME_TX is disabled by this ROADWIRE Gateway build.")

                else:
                    await self.send_error(ws, "BAD_REQUEST", "Unsupported ROADWIRE Gateway message.")
        finally:
            s.clients.discard(ws)


async def main() -> None:
    parser = argparse.ArgumentParser(description="ROADWIRE receive-only SocketCAN gateway")
    parser.add_argument("--interface", default="can0", help="SocketCAN interface, e.g. can0 or vcan0")
    parser.add_argument("--bitrate", type=int, default=500000, choices=SUPPORTED_BITRATES)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--name", default="Linux ROADWIRE Gateway")
    args = parser.parse_args()

    ok, detail = verify_passive_interface(args.interface)
    if not ok:
        raise SystemExit(f"Refusing physical interface: {detail}")

    gw = Gateway(args.interface, args.bitrate, args.name)
    print(f"ROADWIRE Gateway {GATEWAY_VERSION}")
    print(f"Interface: {args.interface} ({detail})")
    print(f"WebSocket: ws://{args.host}:{args.port}")
    print("Physical CAN transmission: LOCKED")

    async with serve(gw.handle, args.host, args.port, max_size=1_000_000):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
