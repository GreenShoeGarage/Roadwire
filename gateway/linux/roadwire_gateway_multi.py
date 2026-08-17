#!/usr/bin/env python3
"""ROADWIRE Gateway 1.1 multi-channel SocketCAN reference.

Receive-only. Never calls bus.send(). FRAME_TX is rejected.
Each physical SocketCAN interface must already be configured listen-only.

Example:
  python roadwire_gateway_multi.py \
    --interface POWERTRAIN=can0 \
    --interface CHASSIS=can1 \
    --host 0.0.0.0 --port 8765
"""
from __future__ import annotations
import argparse, asyncio, json, re, subprocess, time
from dataclasses import dataclass, field
from typing import Any
import can
from websockets.asyncio.server import serve

PROTOCOL='ROADWIRE_GATEWAY'; PROTOCOL_VERSION='1.1'; GATEWAY_VERSION='1.1.0'

def packet(kind:str, **fields:Any)->str:
    return json.dumps({'type':kind,'protocol':PROTOCOL,'version':PROTOCOL_VERSION,**fields},separators=(',',':'))

def details(iface:str)->str:
    try:return subprocess.run(['ip','-details','link','show','dev',iface],check=True,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT).stdout
    except Exception:return ''

def passive(iface:str)->tuple[bool,str]:
    if iface.startswith('vcan'):return True,'virtual SocketCAN interface'
    d=details(iface).lower()
    if 'listen-only' in d or 'listen_only' in d:return True,'SocketCAN reports listen-only'
    return False,'listen-only could not be positively verified for '+iface

def bitrate(iface:str)->int|None:
    m=re.search(r'\bbitrate\s+(\d+)',details(iface).lower());return int(m.group(1)) if m else None

def data_bitrate(iface:str)->int|None:
    m=re.search(r'\bdbitrate\s+(\d+)',details(iface).lower());return int(m.group(1)) if m else None

@dataclass
class Channel:
    label:str; interface:str; bus:can.BusABC|None=None; task:asyncio.Task|None=None; rx:int=0; errors:int=0

@dataclass
class Gateway:
    channels:list[Channel]; name:str='ROADWIRE Linux Multi'; clients:set[Any]=field(default_factory=set); sequence:int=0; listening:bool=False
    def caps(self):
        return packet('CAPABILITIES',protocol_version=PROTOCOL_VERSION,name=self.name,gateway_version=GATEWAY_VERSION,capabilities={
            'classic_can':True,'can_fd':any(data_bitrate(c.interface) is not None for c in self.channels),'listen_only':True,'frame_tx':False,'timestamping':'socketcan',
            'channels':[{'name':c.label,'interface':c.interface,'classic_can':True,'can_fd':data_bitrate(c.interface) is not None,'bitrate':bitrate(c.interface),'data_bitrate':data_bitrate(c.interface)} for c in self.channels]})
    async def err(self,ws,code,msg): await ws.send(packet('ERROR',code=code,message=msg))
    async def start(self):
        for c in self.channels:
            ok,why=passive(c.interface)
            if not ok: return False,why
        for c in self.channels:
            if c.bus is None:c.bus=can.Bus(channel=c.interface,interface='socketcan')
            c.task=asyncio.create_task(self.rx_loop(c))
        self.listening=True;return True,'all channels listening'
    async def stop(self):
        self.listening=False
        for c in self.channels:
            if c.task:
                c.task.cancel()
                try: await c.task
                except asyncio.CancelledError: pass
                c.task=None
            if c.bus:
                try:c.bus.shutdown()
                except Exception:pass
                c.bus=None
    async def rx_loop(self,c:Channel):
        try:
            while c.bus is not None:
                msg=await asyncio.to_thread(c.bus.recv,.1)
                if msg is None:continue
                c.rx+=1
                payload=packet('FRAME_RX',sequence=self.sequence,timestamp=float(msg.timestamp)*1000,wall=int(time.time()*1000),channel=c.label,
                    can_id=int(msg.arbitration_id),extended=bool(msg.is_extended_id),remote=bool(msg.is_remote_frame),fd=bool(getattr(msg,'is_fd',False)),
                    bitrate_switch=bool(getattr(msg,'bitrate_switch',False)),error_state_indicator=bool(getattr(msg,'error_state_indicator',False)),
                    data_bitrate=data_bitrate(c.interface),dlc=int(msg.dlc),data=list(msg.data))
                self.sequence+=1
                for ws in tuple(self.clients):
                    try:await ws.send(payload)
                    except Exception:self.clients.discard(ws)
        except asyncio.CancelledError:raise
        except Exception:c.errors+=1
    async def handle(self,ws):
        self.clients.add(ws)
        try:
            async for raw in ws:
                try:m=json.loads(raw); kind=str(m.get('type','')).upper()
                except Exception:
                    await self.err(ws,'BAD_REQUEST','Expected JSON text object.');continue
                if kind=='HELLO':await ws.send(self.caps())
                elif kind=='CONFIGURE':
                    if m.get('mode')!='LISTEN_ONLY':await self.err(ws,'LISTEN_ONLY_REQUIRED','Only LISTEN_ONLY is accepted.');continue
                    if bool(m.get('can_fd',False)) and not any(data_bitrate(c.interface) is not None for c in self.channels):
                        await self.err(ws,'CAN_FD_UNAVAILABLE','No configured SocketCAN interface reports an FD data bitrate.');continue
                    await ws.send(packet('STATUS',state='CONFIGURED',channels=[c.label for c in self.channels],can_fd=bool(m.get('can_fd',False)),data_bitrate=m.get('data_bitrate')))
                elif kind=='START':
                    if m.get('mode')!='LISTEN_ONLY':await self.err(ws,'LISTEN_ONLY_REQUIRED','START requires LISTEN_ONLY.');continue
                    ok,why=await self.start()
                    if ok:await ws.send(packet('STATUS',state='LISTENING',channels=[c.label for c in self.channels]))
                    else:await self.err(ws,'CAN_INIT_FAILED',why)
                elif kind=='STOP':await self.stop();await ws.send(packet('STATUS',state='STOPPED'))
                elif kind=='PING':await ws.send(packet('PONG',sent_at=m.get('sent_at')))
                elif kind=='FRAME_TX':await self.err(ws,'TX_LOCKED','FRAME_TX is disabled by this ROADWIRE Gateway build.')
                else:await self.err(ws,'BAD_REQUEST','Unsupported ROADWIRE Gateway message.')
        finally:self.clients.discard(ws)

def parse_iface(v:str)->Channel:
    if '=' not in v:raise argparse.ArgumentTypeError('Use LABEL=interface, e.g. POWERTRAIN=can0')
    label,iface=v.split('=',1);return Channel(label.strip(),iface.strip())

async def main(a):
    g=Gateway(a.interface,name=a.name)
    async with serve(g.handle,a.host,a.port,max_size=2**20):
        print(f'{g.name} RWG/{PROTOCOL_VERSION} on ws://{a.host}:{a.port}')
        print('Channels: '+', '.join(f'{c.label}={c.interface}' for c in g.channels))
        await asyncio.Future()

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--interface',action='append',type=parse_iface,required=True);ap.add_argument('--host',default='0.0.0.0');ap.add_argument('--port',type=int,default=8765);ap.add_argument('--name',default='ROADWIRE Linux Multi');args=ap.parse_args()
    try:asyncio.run(main(args))
    except KeyboardInterrupt:pass
