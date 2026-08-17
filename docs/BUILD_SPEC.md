# FIELD INSTRUMENT BUILD PROMPT: ROADWIRE

Build a complete browser-based Field Instrument called **ROADWIRE**.

# ROADWIRE — Vehicle CAN Bus Workbench

ROADWIRE is a local-first diagnostic, visualization, recording, decoding, and analysis instrument for interfacing with an automobile or other vehicle through its CAN bus.

It should support CAN interfaces connected through:

- USB
- Bluetooth / BLE
- Wi-Fi / Ethernet gateways

The primary workflow is:

**CONNECT → OBSERVE → RECORD → IDENTIFY → DECODE → COMPARE → DIAGNOSE → DOCUMENT**

ROADWIRE should make vehicle CAN traffic understandable without requiring the user to work directly with command-line CAN utilities or proprietary diagnostic applications.

The guiding principle is:

> **Traffic becomes signals. Signals become evidence.**

ROADWIRE is primarily a **passive observation and legitimate diagnostic instrument**.

The default operating mode must be read-only.

Transmitting arbitrary CAN frames must never happen accidentally and should only be available through an explicitly enabled Advanced/Lab mode with strong safeguards.

ROADWIRE must not include functionality specifically designed to:

- bypass vehicle security
- defeat immobilizers
- disable braking, steering, airbags, traction control, or other safety systems
- alter odometers
- defeat emissions systems
- bypass authentication or access-control mechanisms
- remotely compromise vehicles

Legitimate diagnostics, development, bench testing, reverse engineering of systems the user owns or is authorized to inspect, and analysis of recorded CAN traffic are in scope.

---

# 1. DESIGN PHILOSOPHY

ROADWIRE should feel like a combination of:

- CAN analyzer
- oscilloscope
- vehicle diagnostic scanner
- packet analyzer
- signal reverse-engineering notebook
- data logger
- engineering evidence system

It should not resemble a generic terminal.

The interface should progressively turn an intimidating stream of hexadecimal CAN frames into an understandable model of:

**BUS → NODE → MESSAGE → SIGNAL → VEHICLE STATE → EVENT**

The user should be able to begin simply:

> Connect my adapter and show me what is happening.

And later progress toward:

> Tell me which CAN signal corresponds to steering angle and show the evidence supporting that conclusion.

---

# 2. CORE APPLICATION PRINCIPLES

ROADWIRE must be:

- local-first
- privacy-preserving
- usable offline after initial installation/loading
- free of telemetry
- usable without creating an account
- explicit about when anything leaves the browser
- resilient to intermittent connectivity
- designed around real engineering evidence rather than unexplained guesses

Persist projects locally using IndexedDB or equivalent browser storage.

Provide:

- automatic saving
- visible SAVE STATUS indicator
- NEW PROJECT
- OPEN PROJECT
- EXPORT PROJECT
- IMPORT PROJECT
- CLEAR PROJECT / FRESH START

Project files should use a documented JSON format.

Large captures may use separate binary or compressed files where appropriate.

---

# 3. TRANSPORT ARCHITECTURE

Design ROADWIRE around a modular transport abstraction.

The CAN-analysis engine must not care whether frames originate from:

- USB
- Bluetooth
- Wi-Fi
- imported capture
- simulator

All transports should normalize incoming traffic into a common internal frame structure.

Example conceptual representation:

```
timestamp
channel
can_id
extended
remote
fd
bitrate_switch
error_state_indicator
dlc
data[]
direction
source

```

The transport abstraction should allow additional adapters to be added later.

---

# 4. USB CAN SUPPORT

Support USB-connected CAN interfaces wherever browser capabilities permit.

Primary browser transport:

**Web Serial API**

Support adapters using common serial CAN protocols where practical, including architectures similar to:

- CANable
- CANtact
- candleLight-compatible bridges
- LAWICEL / SLCAN
- USB-to-CAN serial bridges
- microcontroller CAN gateways
- ESP32 CAN bridges
- RP2040 CAN interfaces
- STM32 CAN adapters

Do not hard-code the application to one vendor.

Create an adapter-driver layer.

Example:

```
Transport
 ├── WebSerial
 │    ├── SLCAN
 │    ├── Generic ASCII CAN
 │    ├── Binary Gateway Protocol
 │    └── Custom Adapter
 │
 ├── Bluetooth
 ├── WiFi
 ├── Replay
 └── Simulator

```

Provide:

- device selection
- connect
- disconnect
- reconnect
- baud rate selection where applicable
- CAN bitrate configuration
- adapter status
- receive count
- dropped-frame count
- parser errors
- data-rate statistics
- firmware information where available

---

# 5. BLUETOOTH SUPPORT

Support Bluetooth Low Energy adapters through the Web Bluetooth API where supported.

Do not assume that generic Bluetooth OBD-II dongles expose raw CAN.

Design Bluetooth support around configurable device profiles.

Support:

- BLE CAN gateway
- custom ESP32 gateway
- vendor-specific BLE adapter
- configurable GATT service/characteristic definitions

Create a Bluetooth Profile Editor allowing advanced users to define:

- service UUID
- RX characteristic
- TX characteristic
- notification characteristic
- packet framing
- MTU assumptions
- encoding

Store profiles locally.

---

# 6. WI-FI CAN SUPPORT

Support network-connected CAN gateways.

Possible transports:

- WebSocket
- secure WebSocket
- HTTP streaming where appropriate
- local gateway protocol

Typical topology:

```
VEHICLE CAN BUS
      │
CAN TRANSCEIVER
      │
ESP32 / SBC / CAN GATEWAY
      │
     Wi-Fi
      │
   ROADWIRE

```

Allow configuration of:

- gateway hostname/IP
- port
- protocol
- channel
- reconnect behavior

Do not require cloud infrastructure.

The preferred architecture is:

**Vehicle → Local Gateway → Browser**

rather than routing vehicle data through an Internet server.

---

# 7. OBD-II MODE

Provide an optional OBD-II workspace.

Support legitimate diagnostic requests through compatible adapters.

Provide a user-friendly interface for common OBD-II parameters such as:

- engine RPM
- vehicle speed
- throttle position
- coolant temperature
- intake temperature
- manifold pressure
- mass airflow
- fuel level
- calculated engine load
- control-module voltage
- diagnostic trouble codes

Separate:

**OBD-II diagnostic data**

from:

**raw CAN traffic**

The user should clearly understand which interface is being used.

Do not imply that every ELM327-compatible device provides transparent raw CAN access.

---

# 8. CONNECTION WORKSPACE

Create a dedicated CONNECT workspace.

Display:

## Adapter

- transport
- device
- manufacturer
- firmware
- connection state

## CAN Channel

- CAN
- CAN FD
- bitrate
- data bitrate
- standard/extended frames
- termination status if provided by hardware

## Traffic

- frames/sec
- bits/sec
- utilization
- RX frames
- TX frames
- dropped frames
- errors

Show a prominent connection indicator:

**OFFLINE / CONNECTING / CONNECTED / ERROR**

---

# 9. LIVE CAN MONITOR

Provide a high-performance live CAN frame viewer.

Columns:

- timestamp
- Δ time
- channel
- direction
- CAN ID
- ID format
- DLC
- data bytes
- rate
- count
- decoded signals
- notes

Support:

- pause
- resume
- clear
- freeze
- search
- filters
- sorting
- hexadecimal
- decimal
- binary

Allow column resizing and hiding.

The viewer must remain responsive with high frame rates.

Use virtualization rather than attempting to render thousands of DOM rows simultaneously.

---

# 10. MESSAGE AGGREGATOR

Raw sequential traffic is often difficult to understand.

Provide an **ID View** that collapses traffic into one row per CAN identifier.

Example:

| IDRateCountDLCLast DataChanged Bytes |
| ------------------------------------ |

Update each row in place.

Highlight bytes that changed since the previous frame.

Provide adjustable change persistence:

- flash
- 250 ms
- 1 sec
- persistent change mark

This should be one of ROADWIRE's primary reverse-engineering views.

---

# 11. BYTE CHANGE VISUALIZER

For each CAN ID, show the eight bytes graphically.

Example:

```
ID 0x2A1

BYTE   0    1    2    3    4    5    6    7
HEX   00   4F   A2   01   FF   20   00   C7

```

Provide:

- byte-change highlighting
- bit-level change highlighting
- binary representation
- little-endian interpretation
- big-endian interpretation
- signed/unsigned interpretation

The user should be able to click any byte or bit and graph it over time.

---

# 12. SIGNAL EXPLORER

Allow users to define candidate signals within CAN messages.

Signal properties:

- name
- CAN ID
- start bit
- length
- byte order
- signed/unsigned
- scale
- offset
- unit
- minimum
- maximum
- description
- confidence
- evidence

Decode using:

```
physical_value = raw_value × scale + offset

```

Support:

- Intel/little endian
- Motorola/big endian

Provide live previews while signal definitions are edited.

---

# 13. BIT MATRIX VIEW

Create a 64-bit matrix for each classic CAN frame.

Example:

```
BYTE 0  [0][1][2][3][4][5][6][7]
BYTE 1  [8][9][10]...
...
BYTE 7

```

Allow:

- selection of contiguous bit ranges
- live value display
- signed/unsigned interpretation
- endian switching
- signal creation from selection

Color or otherwise visually indicate:

- static bits
- frequently changing bits
- slowly changing bits
- correlated bits

Do not rely on color alone.

---

# 14. CAN FD

Design the architecture to support CAN FD.

Where hardware and transport permit, support:

- payloads up to 64 bytes
- bitrate switching
- CAN FD flag
- error-state indicator

Do not assume every adapter supports CAN FD.

Display adapter capability explicitly.

---

# 15. TRACE RECORDING

Provide capture controls:

**START RECORDING**

**STOP RECORDING**

**MARK EVENT**

**ADD NOTE**

Record:

- timestamp
- interface
- channel
- frame
- connection events
- user markers
- annotations

Allow event markers such as:

```
Ignition ON
Pressed brake pedal
Turned steering wheel left
Driver door opened
Window switch pressed
Engine started
Vehicle moved

```

These markers become crucial evidence for signal identification.

---

# 16. EVENT MARKERS

Provide a large MARK EVENT button suitable for use during vehicle testing.

The user should be able to quickly enter:

- label
- category
- note

or use predefined buttons.

Example configurable buttons:

**BRAKE**

**ACCELERATOR**

**LEFT TURN**

**RIGHT TURN**

**DOOR**

**LIGHTS**

**GEAR**

**CUSTOM**

Markers must appear on all timeline graphs.

---

# 17. TIMELINE

Create a synchronized timeline showing:

- frame activity
- CAN ID activity
- decoded signals
- user event markers
- connection events

Allow:

- zoom
- pan
- selection
- measurement cursors
- time delta measurement

Selecting a time range should filter the rest of the application.

---

# 18. SIGNAL PLOTTER

Allow any decoded or candidate signal to be graphed.

Support:

- multiple traces
- shared timeline
- separate Y axes where required
- auto scaling
- fixed scaling
- cursor values
- min/max/average
- sample rate

Examples:

```
Vehicle Speed
Engine RPM
Steering Angle
Brake Position
Throttle Position

```

Graphs must work for both live and recorded data.

---

# 19. CHANGE DETECTOR

Create a reverse-engineering workspace called **CHANGE**.

Workflow:

1. Capture baseline traffic.
2. Perform one physical action.
3. Capture changed traffic.
4. Compare.

ROADWIRE should identify:

- CAN IDs that appeared
- IDs that disappeared
- IDs whose rates changed
- bytes that changed
- bits that changed
- values strongly correlated with the event

Example:

```
EVENT: Driver door opened

LIKELY RELATED

0x391 Byte 2 Bit 4
Confidence: HIGH

Baseline: 0
Door Open: 1
Door Closed: 0

```

This does not need to automatically declare the semantic meaning true.

Instead label hypotheses clearly.

---

# 20. DIFFERENTIAL CAPTURE ANALYSIS

Allow two captures to be compared.

Example:

**Capture A — Vehicle stationary**

versus

**Capture B — Vehicle moving**

Provide differences in:

- CAN IDs
- rate
- DLC
- changing bytes
- changing bits
- value ranges
- activity

Allow comparisons such as:

```
Ignition OFF vs ON
Door closed vs open
Engine OFF vs running
Stationary vs moving
Steering centered vs left

```

---

# 21. CORRELATION ENGINE

Provide statistical tools for discovering potential signal relationships.

For each candidate byte/bit/signal calculate useful indicators such as:

- Pearson correlation
- rank correlation where practical
- edge/event correlation
- monotonicity
- periodicity
- change frequency
- entropy
- range
- repeatability

Example:

```
Candidate signal correlated with OBD-II vehicle speed

CAN ID: 0x1A6
Bits: 15:0
Correlation: 0.997
Possible scale: 0.01 km/h
Confidence: HIGH

```

Treat all generated interpretations as hypotheses until confirmed.

---

# 22. KNOWN REFERENCE CHANNELS

Allow trusted reference data to be recorded simultaneously.

Examples:

- OBD-II RPM
- OBD-II speed
- GPS speed
- accelerometer
- user-entered measurements

This enables unknown CAN signals to be correlated against known values.

---

# 23. DBC SUPPORT

Support CAN database files.

Import:

- `.dbc`

Parse:

- messages
- signals
- enums
- scaling
- units
- nodes
- comments

Use imported DBC definitions to decode live and recorded traffic.

Provide a DBC browser.

Allow locally created signal definitions to be exported to DBC where technically appropriate.

Do not overwrite imported DBC files without explicit action.

---

# 24. MESSAGE INSPECTOR

Selecting a CAN ID should open a detailed inspector.

Show:

## Identity

- CAN ID
- hexadecimal
- decimal
- standard/extended
- channel

## Traffic

- frequency
- period
- jitter
- count
- first seen
- last seen

## Payload

- current bytes
- binary representation
- changing bytes
- changing bits

## Statistics

For each byte:

- minimum
- maximum
- mean
- unique values
- entropy
- change frequency

## Signals

List known and candidate signals.

---

# 25. PERIODICITY ANALYZER

Analyze transmission timing.

For each CAN ID calculate:

- average period
- minimum period
- maximum period
- jitter
- frequency
- missing-frame events

Detect common patterns such as:

```
10 ms
20 ms
50 ms
100 ms
500 ms
1 s
event-driven

```

Display a histogram of inter-frame timing.

---

# 26. BUS LOAD

Calculate estimated CAN utilization.

Display:

```
Bus Utilization: 37%

```

Include:

- frame rate
- estimated bit rate
- peak utilization
- average utilization

Explain that exact utilization may depend on bit stuffing and physical-layer details.

---

# 27. NODE / ECU MODEL

Allow users to organize observed traffic into hypothesized nodes.

Example:

```
POWERTRAIN
BODY CONTROL
INSTRUMENT CLUSTER
ABS
STEERING
HVAC
INFOTAINMENT

```

Do not claim a node identity solely from a CAN ID unless evidence supports it.

Allow:

- confidence
- notes
- supporting evidence

---

# 28. VEHICLE PROJECT

Each ROADWIRE project should represent one vehicle or bench system.

Metadata:

- project name
- vehicle nickname
- manufacturer
- model
- year
- platform
- VIN — optional
- CAN channel
- bitrate
- adapter
- notes

Treat VINs and vehicle identifiers as private local data.

Never send them externally.

---

# 29. MULTI-BUS SUPPORT

Vehicles may contain several CAN networks.

Support conceptual channels such as:

```
CAN-A
CAN-B
POWERTRAIN
BODY
CHASSIS
DIAGNOSTIC
INFOTAINMENT

```

The user should be able to associate interfaces with channels.

Never assume these names correspond to a specific manufacturer's architecture.

---

# 30. FILTER ENGINE

Provide powerful filtering.

Filter by:

- CAN ID
- ID range
- mask
- channel
- DLC
- byte value
- changing data
- rate
- direction
- known/unknown
- annotation
- signal
- event time range

Examples:

```
ID == 0x321
ID between 0x300 and 0x3FF
Byte 2 changed
DLC == 8
Rate > 20 Hz
Unknown messages only

```

Allow filters to be saved.

---

# 31. SEARCH

Global search should find:

- CAN IDs
- signal names
- units
- notes
- event markers
- ECU hypotheses
- DBC definitions
- captures

Typing:

```
steering

```

should surface all related material across the project.

---

# 32. LIVE DASHBOARD

Allow users to construct a custom instrument panel.

Widgets:

- numeric display
- gauge
- bar
- graph
- status indicator
- text
- bit indicator
- CAN message
- event counter

Example dashboard:

```
RPM
Vehicle Speed
Throttle
Coolant Temperature
Steering Angle
Brake
Gear

```

Provide drag-and-drop layout.

Persist dashboard configuration.

---

# 33. PACKET RATE HEATMAP

Create a visual overview of the CAN identifier space.

CAN IDs should be represented by activity.

The user should quickly see:

- high-rate traffic
- low-rate traffic
- inactive regions
- recently changed IDs

Clicking an identifier should open the message inspector.

---

# 34. REVERSE-ENGINEERING NOTEBOOK

Provide an integrated engineering notebook.

Users should record observations such as:

```
Hypothesis:
0x2A1 bits 0–15 may represent steering angle.

Evidence:
Value centers around 32768 when wheel is centered.

Test:
Rotate wheel left and right.

Result:
Value decreases left and increases right.

Possible conversion:
(raw - 32768) × 0.1 degrees

Confidence:
HIGH

```

Link notes directly to:

- CAN IDs
- signals
- captures
- events
- timeline ranges

---

# 35. HYPOTHESIS SYSTEM

Signal discovery should use explicit hypothesis states.

Example:

```
UNTESTED
POSSIBLE
LIKELY
CONFIRMED
REJECTED

```

Each hypothesis should contain:

- proposed meaning
- CAN ID
- bits
- encoding
- units
- evidence
- tests performed
- confidence
- notes

This prevents speculation from becoming undocumented “fact.”

---

# 36. EVIDENCE REGISTER

Maintain an evidence register.

Evidence might include:

- capture
- event marker
- graph
- differential analysis
- OBD comparison
- DBC definition
- user observation
- test result

Every confirmed signal should be traceable to supporting evidence.

---

# 37. BASELINES

Allow projects to create named baselines.

Examples:

```
Factory configuration
Before repair
After repair
Firmware A
Firmware B
Vehicle cold
Vehicle warm

```

Baselines should include:

- message inventory
- message frequencies
- signal definitions
- DBC
- notes
- captures

---

# 38. BASELINE COMPARISON

Compare two baselines.

Identify:

- new CAN IDs
- missing CAN IDs
- changed rates
- DLC changes
- signal changes
- changed constant bytes
- newly active messages

Generate a structured comparison report.

---

# 39. DIAGNOSTIC TROUBLE CODES

When operating through an appropriate diagnostic adapter, provide a DTC workspace.

Support legitimate diagnostic operations such as:

- read stored DTCs
- read pending DTCs
- decode standardized DTC descriptions
- snapshot results

Clearing DTCs should require explicit confirmation and be separated from read-only operation.

Never clear diagnostic information automatically.

---

# 40. READ-ONLY MODE

ROADWIRE must start in:

**PASSIVE / READ-ONLY MODE**

This should be visible prominently.

Example:

```
BUS MODE
● PASSIVE

```

The application should not transmit arbitrary CAN frames while passive mode is active.

---

# 41. TRANSMISSION SAFETY

If CAN transmission capability is implemented for legitimate bench development and authorized diagnostic use, isolate it behind:

**LAB MODE**

Lab Mode must:

- be disabled by default
- show a persistent warning
- require explicit activation
- clearly distinguish RX and TX
- never begin periodic transmission automatically
- display the selected interface/channel
- provide an immediate STOP TX control

Do not provide canned functionality intended to disable or manipulate safety-critical vehicle systems.

Encourage transmit testing using:

- bench ECUs
- isolated test networks
- simulators
- development hardware

rather than active public-road vehicles.

---

# 42. FRAME BUILDER

Within Lab Mode, optionally provide a generic CAN frame builder for authorized bench testing.

Fields:

- CAN ID
- standard/extended
- DLC
- payload
- CAN FD
- channel

Provide hexadecimal and binary editing.

Transmission must always require a deliberate user action.

No hidden transmission.

No automatic replay upon connection.

---

# 43. REPLAY

Allow recorded CAN captures to be replayed **inside the ROADWIRE analysis engine** without physical transmission.

This should be called:

**VIRTUAL REPLAY**

It allows:

- testing decoders
- graphs
- filters
- dashboards
- DBC definitions

without sending traffic onto a real vehicle network.

Physical bus replay, if ever implemented, must be isolated within Lab Mode and clearly differentiated.

---

# 44. SIMULATOR

Include a built-in CAN simulator.

This is essential for development and demonstration without a vehicle.

Provide a sample simulated automobile with signals such as:

- RPM
- speed
- steering
- accelerator
- brake
- door
- turn signals
- coolant temperature

Generate realistic periodic messages.

The simulator should support:

```
IGNITION
START ENGINE
ACCELERATE
BRAKE
STEER
OPEN DOOR
TURN SIGNAL

```

Simulation data must be clearly labeled **SIMULATED**.

---

# 45. IMPORT CAPTURE

Support offline analysis of captures.

Architect for formats such as:

- CSV
- JSON
- candump/log-style text
- ASC where practical
- project-native capture files

Import should not require connecting hardware.

---

# 46. EXPORT

Allow export of:

- capture
- filtered capture
- decoded data
- signal definitions
- project
- hypotheses
- evidence
- baseline comparison

Formats:

- JSON
- CSV
- DBC where appropriate
- human-readable report

---

# 47. REPORT

Generate an engineering-quality report containing:

## Project

Vehicle/system information.

## Interface

Adapter and connection configuration.

## Capture

Duration, frame count, CAN settings.

## Message Inventory

Observed CAN IDs and statistics.

## Signals

Known and hypothesized decoded signals.

## Tests

Events and experiments performed.

## Evidence

Supporting observations.

## Findings

Important differences or anomalies.

## Confidence

Confidence associated with inferred signal meanings.

## Limitations

Any assumptions or incomplete conclusions.

Provide print/PDF-friendly formatting.

---

# 48. FINDINGS SYSTEM

ROADWIRE should create findings for meaningful anomalies.

Examples:

```
NEW MESSAGE DETECTED

CAN ID 0x472 was present in Capture B but not Capture A.

```

or:

```
MESSAGE PERIOD CHANGED

0x221
Baseline: 20 ms
Current: 100 ms

```

Each finding should include:

- category
- severity
- confidence
- evidence
- status
- notes

Severity:

```
INFO
LOW
MEDIUM
HIGH

```

Confidence:

```
LOW
MEDIUM
HIGH

```

Severity and confidence must remain independent.

---

# 49. EASY MODE

ROADWIRE should open in Easy Mode.

Navigation:

```
CONNECT
LIVE
RECORD
SIGNALS
COMPARE
DASHBOARD
REPORT

```

Hide low-level details unless needed.

Example workflow:

```
1. Connect CAN adapter.
2. Start recording.
3. Perform one vehicle action.
4. Mark the event.
5. Stop recording.
6. ROADWIRE identifies traffic that changed.

```

---

# 50. ADVANCED MODE

Advanced Mode exposes:

```
FRAMES
IDS
BITS
TIMING
FILTERS
DBC
CORRELATION
HYPOTHESES
EVIDENCE
BASELINES
TRANSPORT
LAB

```

Switching modes should not change or delete project data.

It only changes interface complexity.

---

# 51. UI LAYOUT

Use a professional Field Instrument interface.

Desktop:

```
┌──────────────────────────────────────────────────────────┐
│ ROADWIRE                     CONNECTED     PASSIVE  vX.X │
├──────────────┬───────────────────────────────────────────┤
│              │                                           │
│ NAVIGATION   │              WORKSPACE                    │
│              │                                           │
│ CONNECT      │                                           │
│ LIVE         │                                           │
│ RECORD       │                                           │
│ SIGNALS      │                                           │
│ COMPARE      │                                           │
│ DASHBOARD    │                                           │
│ REPORT       │                                           │
│              │                                           │
├──────────────┴───────────────────────────────────────────┤
│ RX 125,843 │ 2,351 fps │ BUS 31% │ AUTOSAVED ●          │
└──────────────────────────────────────────────────────────┘

```

Use collapsible navigation.

On mobile, replace permanent sidebars with accessible drawers or bottom navigation.

Never allow status indicators to overlap mobile navigation controls.

---

# 52. VISUAL LANGUAGE

ROADWIRE should look like an actual engineering instrument.

Use:

- dense but readable information presentation
- clear typography
- restrained borders
- hierarchical spacing
- good contrast
- subtle technical styling
- excellent dark mode

Avoid:

- oversized cards
- excessive gradients
- neon cyberpunk styling
- decorative animations
- giant empty areas
- fake terminal aesthetics

Make the traffic itself visually interesting.

---

# 53. DARK AND LIGHT THEMES

Provide:

- DARK
- LIGHT
- SYSTEM

All icons and controls must remain clearly visible in every theme.

Icons must not disappear against dark backgrounds.

Do not encode state using color alone.

---

# 54. RESPONSIVE DESIGN

ROADWIRE must work well on:

- desktop
- laptop
- tablet
- mobile

The live packet table may transform into compact message cards on narrow screens.

Mobile should still provide quick access to:

- connection
- capture controls
- event marking
- dashboard
- current bus status

A phone should be useful as a field companion while performing physical vehicle tests.

---

# 55. PERFORMANCE

CAN traffic can be high-volume.

The application must avoid naive UI implementations.

Use:

- bounded live buffers
- virtualized tables
- worker threads where appropriate
- incremental statistics
- efficient binary representations
- throttled UI refresh

Do not perform full-dataset recalculations for every incoming packet.

Recording and visualization should be architecturally separated.

---

# 56. WEB WORKERS

Move expensive analysis away from the UI thread where practical.

Workers may handle:

- frame parsing
- statistics
- correlation
- capture processing
- differential analysis
- DBC decoding

The UI must remain responsive during long captures.

---

# 57. LARGE CAPTURES

Support long recording sessions.

Do not assume the full capture should remain as JavaScript objects in RAM.

Architect for:

- chunked storage
- IndexedDB
- incremental analysis
- bounded visualization windows
- streamed export

Display project storage usage.

---

# 58. AUTOSAVE

Autosave project configuration whenever it changes.

Provide status:

```
● SAVED
● SAVING
● UNSAVED
● ERROR

```

Capture data should be persisted incrementally.

A browser crash should not destroy an entire capture if technically avoidable.

---

# 59. PROJECT HISTORY

Maintain a lightweight activity history.

Example:

```
19:21 Adapter connected
19:23 Capture started
19:24 Event: Brake pedal
19:25 Capture stopped
19:27 Signal hypothesis created
19:33 Hypothesis marked LIKELY

```

This should become part of the engineering record.

---

# 60. KEYBOARD SHORTCUTS

Provide useful shortcuts.

Examples:

```
Space      Pause/resume live view
R          Start/stop recording
M          Mark event
F          Filter
/          Search
Esc        Close inspector/dialog

```

Do not allow a single accidental shortcut to transmit onto the CAN bus.

---

# 61. HARDWARE CAPABILITY INSPECTOR

ROADWIRE should display what the connected adapter actually supports.

Example:

```
ADAPTER CAPABILITIES

Classic CAN     YES
CAN FD          YES
Listen Only     YES
Hardware Filter YES
Termination     UNKNOWN
TX              YES
Timestamping    HARDWARE
Channels        2

```

Never expose unsupported controls as if they work.

---

# 62. CONNECTION DIAGNOSTICS

When connection fails, provide useful diagnostics.

Instead of:

```
Connection failed.

```

show:

```
USB adapter detected but no CAN frames received.

Check:

• CAN-H / CAN-L wiring
• common ground
• bus bitrate
• termination
• ignition state
• adapter listen-only configuration

```

Avoid pretending that ROADWIRE can electrically diagnose conditions the adapter does not report.

---

# 63. ADAPTER TEST

Provide a connection self-test.

Check what can reasonably be checked:

- serial connection
- protocol response
- adapter firmware
- CAN channel initialization
- frame reception
- parser validity

Results:

```
USB                PASS
Adapter protocol   PASS
CAN initialized    PASS
Frames received    PASS
Parser errors      0

```

---

# 64. BITRATE ASSISTANT

Provide common CAN bitrate selections:

```
33.333 kbit/s
50 kbit/s
83.333 kbit/s
100 kbit/s
125 kbit/s
250 kbit/s
500 kbit/s
1 Mbit/s

```

Where hardware supports safe passive bitrate detection, expose it.

Do not implement active probing that transmits onto an unknown bus by default.

---

# 65. PHYSICAL CONNECTION GUIDE

Include an integrated reference page explaining:

- CAN-H
- CAN-L
- ground
- termination
- OBD-II connector basics
- listen-only mode
- why incorrect wiring can disrupt a vehicle network

For OBD-II vehicles, document commonly encountered CAN pins as a reference while warning that manufacturer-specific networks vary.

Keep physical-connection guidance focused on observation and diagnostics.

---

# 66. PRIVACY

Vehicle data can reveal sensitive information.

ROADWIRE must:

- perform analysis locally
- avoid analytics
- avoid telemetry
- avoid cloud upload
- never upload VINs
- never upload captures
- never upload location data

If an optional future network integration is introduced, it must require explicit user action and make transmitted data obvious.

---

# 67. SECURITY MODEL

Treat connected CAN hardware as untrusted input.

Validate:

- packet lengths
- framing
- IDs
- timestamps
- DBC files
- imported captures
- gateway messages

Prevent malformed packets from destabilizing the application.

Never execute imported content as code.

---

# 68. DEMO PROJECT

Include an optional demo vehicle project.

It should contain simulated captures demonstrating:

- engine start
- acceleration
- braking
- steering
- door state

Include several already-decoded signals plus several unknown signals.

The demo should teach the workflow:

**OBSERVE → MARK → COMPARE → HYPOTHESIZE → VERIFY**

Provide a separate:

**LOAD DEMO**

button.

A new project must otherwise start empty.

---

# 69. FRESH START

Provide:

**NEW EMPTY PROJECT**

and

**CLEAR ALL LOCAL DATA**

Do not silently repopulate sample data after the user clears a project.

Demo data should only appear when explicitly requested.

---

# 70. HELP SYSTEM

Provide contextual help explaining terms such as:

- CAN ID
- arbitration ID
- DLC
- extended frame
- CAN FD
- endian
- signal
- scale
- offset
- bitrate
- DBC
- periodicity
- bus load
- correlation

Tooltips should explain controls without requiring external documentation.

---

# 71. VERSIONING

Display the ROADWIRE version prominently in the interface.

Example:

```
ROADWIRE v0.1.0

```

Increment the visible version whenever meaningful functionality changes.

The visible interface version and application metadata must remain synchronized.

---

# 72. TECHNICAL ARCHITECTURE

Prefer a modular architecture conceptually structured as:

```
ROADWIRE
│
├── Transport Layer
│   ├── Web Serial
│   ├── Web Bluetooth
│   ├── WebSocket
│   └── Replay
│
├── Adapter Layer
│   ├── SLCAN
│   ├── BLE Gateway
│   ├── WiFi Gateway
│   └── Simulator
│
├── CAN Engine
│   ├── Frame Normalizer
│   ├── Message Database
│   ├── Statistics
│   ├── Filtering
│   └── Recording
│
├── Decode Engine
│   ├── Signals
│   ├── DBC
│   ├── Scaling
│   └── Enumerations
│
├── Analysis Engine
│   ├── Differential Analysis
│   ├── Timing
│   ├── Correlation
│   └── Change Detection
│
├── Evidence Layer
│   ├── Captures
│   ├── Events
│   ├── Hypotheses
│   ├── Findings
│   └── Baselines
│
└── Presentation Layer
    ├── Live Monitor
    ├── Signal Explorer
    ├── Timeline
    ├── Dashboard
    └── Reports

```

Keep transport-specific code isolated from the analysis engine.

---

# 73. OPTIONAL COMPANION GATEWAY

Because browsers cannot directly access arbitrary TCP sockets and browser hardware APIs vary by platform, design an optional open local gateway protocol.

A small gateway could run on:

- ESP32
- Raspberry Pi
- Linux SBC
- laptop
- microcontroller with CAN controller

The gateway should translate:

```
CAN ↔ USB Serial
CAN ↔ BLE
CAN ↔ WebSocket/Wi-Fi

```

Define a simple documented protocol so users can build compatible hardware.

Do not make the gateway dependent on ROADWIRE cloud infrastructure.

---

# 74. ROADWIRE GATEWAY PROTOCOL

Define a transport-neutral protocol supporting at minimum:

```
HELLO
CAPABILITIES
CONFIGURE
START
STOP
FRAME_RX
FRAME_TX
STATUS
ERROR
PING

```

A received frame should conceptually include:

```
sequence
timestamp
channel
CAN ID
flags
DLC
payload

```

Design the protocol so that future versions can support:

- CAN FD
- multiple channels
- hardware timestamps
- bus errors
- adapter diagnostics

Version the protocol independently from the ROADWIRE application.

---

# 75. DEVELOPMENT PRIORITIES

Build ROADWIRE incrementally.

## Phase 1 — Foundation

Implement:

- application shell
- project storage
- dark/light mode
- Web Serial connection
- SLCAN-style adapter support
- simulator
- live frame monitor
- ID aggregator
- capture recording
- CSV/JSON export

## Phase 2 — Analysis

Implement:

- message inspector
- byte-change visualization
- bit matrix
- timing analysis
- filters
- signal definitions
- graphs
- event markers

## Phase 3 — Reverse Engineering

Implement:

- differential captures
- correlation
- hypotheses
- evidence
- signal discovery workflow
- baselines

## Phase 4 — Vehicle Diagnostics

Implement:

- OBD-II workspace
- standard PIDs
- DTC reading
- reference signal capture

## Phase 5 — Extended Connectivity

Implement:

- BLE
- WebSocket Wi-Fi gateway
- configurable adapter profiles
- gateway protocol

## Phase 6 — Advanced Ecosystem

Implement:

- DBC import/export
- CAN FD
- dashboards
- reports
- multi-channel support
- hardware capability discovery

---

# 76. DEFINITION OF DONE

ROADWIRE should eventually allow the following real workflow:

1. Connect a USB CAN adapter to a laptop.
2. Open ROADWIRE.
3. Select the adapter.
4. Configure 500 kbit/s CAN.
5. Enter listen-only mode.
6. Observe live frames.
7. Start a capture.
8. Mark **STEERING LEFT**.
9. Turn the wheel.
10. Mark **STEERING CENTER**.
11. Stop capture.
12. Ask ROADWIRE to identify which data changed.
13. Inspect a likely CAN ID.
14. Graph candidate bits.
15. Define a possible steering-angle signal.
16. Repeat the experiment.
17. Compare the results.
18. Mark the hypothesis CONFIRMED.
19. Add the signal to the project database.
20. Export the project and engineering report.

At every stage, ROADWIRE should preserve the evidence that led from an unknown stream of hexadecimal traffic to the decoded signal.

---

# 77. PRODUCT IDENTITY

Display:

**ROADWIRE**

**Vehicle CAN Bus Workbench**

Suggested tagline:

> **Listen to the machine. Find the signal.**

Alternative:

> **Bus traffic becomes engineering evidence.**

The finished application should feel capable enough for an automotive engineer, embedded developer, maker, restoration specialist, diagnostic technician, researcher, or vehicle owner performing authorized investigation of their own equipment.

It should make CAN exploration substantially easier without hiding the underlying engineering from the user.

Most importantly:

**ROADWIRE should encourage observation before intervention.**

The first button should be **CONNECT**.

The second should be **LISTEN**.

Transmission should never be the center of the application.