# LSN-A-0002 rev A (HAT): independent pre-order review

- Board: LSN-A-0002 sensor board as a HAT on Raspberry Pi header pins 1 to 6, 37 x 21 mm, 2 layers (ECR-006)
- Reviewed: branch `ecr/006-stacked-sensor-pcb` at 5935658, 2026-12-10
- Reviewer: Claude (AI agent, an independent session; it did not design the board). AI output is input:
  each finding is in `02_design/reviews/findings.csv` (ECR6-45 to ECR6-50) for kc to accept or reject.
- Not repeated here: findings ECR6-35 to ECR6-44.
- Method: KiCad 10 checks and exports run again from the sources; netlist walked pin by pin; board read
  with the pcbnew API; assembly STEP (`LSN-A-0001_assembly_rev_C.step`, Fusion v50) and the base and lid
  STLs measured with the reviewer's own scripts (Fusion was not opened). Bosch sources read as web or text
  pages only: BMP5 Sensor API v1.5.0 (`bmp5_defs.h`, `bmp5.c`, github.com/boschsensortec/BMP5_SensorAPI),
  the Bosch BMP581 product page, and SparkFun's Qwiic BMP581 board file (Eagle `.brd`, as an independent
  land pattern and pin-out). The Bosch datasheet PDF (BST-BMP581-DS004) was not opened.

## Scorecard

| Area | Result |
|---|---|
| ERC | 0 errors, 0 warnings (4 check types ignored in the project, as before) |
| DRC with schematic parity | 0 unconnected, 0 parity issues; 14 warnings, all "footprint does not match the library" (design notes still say 16) |
| Fab outputs against the board | Gerbers (copper, mask, paste, edge) identical to a fresh export; silkscreen differs only because the committed set subtracts the mask; drill: 0.3 mm vias, 1.0 mm J1 holes, one 2.7 mm NPTH. Zip and folder copies identical |
| JLCPCB BOM and placement | 15 parts placed, 11 lines, J1 left out (fitted by hand); every CPL position equals the board; U7 270 = 0 + the -90 correction; no other corrections needed by the earlier previews |
| Pi header mapping | J1 pad n on header pin n: pad 1 4.87 mm along and 1.27 mm in from MP1, as the Pi's pin 1 from its corner hole; pin 1 at the SD-card end; pins 2 and 4 (5 V) not connected. Confirmed in the assembly STEP: socket centred over pins 1 to 6 and the screw on the Pi's corner hole |
| Nets | 3.3 V from pin 1 through F1; SDA pin 3, SCL pin 5, GND pin 6; no pull-ups on the board (the Pi's 1.8 kohm); addresses SHT40 0x44, BMP581 0x46, M24C02 0x50, SGP40 0x59, none shared |
| BMP581 land pattern and pins | Agrees with SparkFun's BMP581 package: same pad order (pin 1 top right, 2 pads on the top and bottom sides, 3 on the left and right), pins 1 and 10 to the supply, 3, 8, 9 to GND, 2 SCL, 4 SDA, 5 SDO, 6 CSB, 7 INT. Pads 0.3 x 0.375 mm at 0.7875 mm (SparkFun 0.25 x 0.275 at 0.7625). Only the pads' own tracks run inside the one mask opening; no other net passes between pads |
| BMP581 wiring | CSB to 3.3 V, SDO to GND (0x46, `BMP5_I2C_ADDR_PRIM`), C5 and C6 at the supply pins; **INT to GND: finding 1** |
| BMP581 register reader | Addresses, bit fields and scaling all match `bmp5_defs.h` and `bmp5.c`; **set-up order: finding 3** |
| Socket and standoff stack (STEP) | Board 11.94 mm above the Pi; socket bottom 3.41 mm above the Pi, 0.9 mm above the header's base; tails 1.5 mm through the board |
| Housing | No interference: board 0.93 mm above the divider, 1.0 mm from the header-side wall, 1.1 mm from the divider at the neck; lid underside 26.0 mm, 1.9 mm above J2 and 3.1 mm above the screw head; J2's mouth faces an opening in the lid (x -23 to -15, y -5.5 to -13.5), so a plug can go in |
| Hand soldering of J1 | Thermal spokes on pad 6 (0.4 mm, 0.3 mm gap); **5 V pads in the GND pour: finding 2** |
| Assembly steps 4 and 5, PDF, traveller | PDF and traveller match `steps.json`; **step 4 holding the socket square: finding 5** |
| AN-001 and AN-002 | BMP581 range, address and supply right; **one stale line: finding 4** |

## Findings, by severity

### 1. High: the BMP581's INT pin is tied to GND (ECR6-45)

**Evidence:** netlist: U4 pin 7 (INT) is on GND. Design notes: "INT not used, to GND", from BST-BMP581-DS004.
Bosch's API (`bmp5_defs.h`) gives INT_CONFIG (0x14) a push-pull or open-drain choice (`int_od`, push-pull = 0)
and an active-low or active-high choice (`int_pol`), so INT is an output that can drive high. SparkFun's
Qwiic BMP581 takes INT to its own pad, not to GND. Adafruit's BMP5xx library, a likely later driver, sets INT
push-pull, active high, latched and enabled when it starts: with INT on GND that would drive a short at
every new reading, on the sensor that sits next to the SHT40. INT_CONFIG's reset value, and whether the pin
is driven while interrupts are off, are in the datasheet, which was not read.

**Fix:** before ordering, leave U4 pin 7 not connected: remove the GND link in `th_pressure.kicad_sch` and
pad 7's track, re-run DRC, re-export, and re-upload to JLCPCB (the quote should not change). Or quote the
datasheet's words that INT may be tied to GND in the design notes. Reason: an output left open is always
safe; a grounded one is safe only as long as no software ever turns it on.

### 2. Medium: the 5 V pads of J1 sit in the top-side GND pour, on the side the builder solders (ECR6-46)

**Evidence:** J1 pads 2 and 4 carry the Pi's 5 V through the socket. They are not connected on the board,
but the top-side GND pour runs round them at 0.25 mm, and pad 4 is 0.84 mm from GND pad 6. The builder
hand-solders these six joints (step 4). A bridge from pad 2 or 4 to the pour or to pad 6 shorts the Pi's
5 V rail to GND. The header's 5 V comes straight from the Pi's power input, and nothing on the HAT limits
it (F1 is on 3.3 V only).

**Fix:** set a local clearance of 0.5 mm or more round pads 2 and 4 on F.Cu, or pull the pour back from
them with a keep-out. Add one check to step 4 and the traveller: with a meter on beep, no beep between
pads 4 and 6, or between 2 and 6, and no steady beep between 1 and 6. Reason: two small changes, and the
check catches the one fault on this board that could damage the Pi.

### 3. Medium: bringup.py writes the BMP581's set-up while the part may be in deep standby (ECR6-47)

**Evidence:** `BMP581.__init__` first writes ODR_CONFIG = 0x70 (standby, deep standby allowed, 1 Hz), then
OSR_CONFIG, then 0xF1. In Bosch's `bmp5.c`, an ODR slower than 5 Hz (0x1C > `BMP5_ODR_05_HZ` 0x18) with
deep standby allowed and the IIR bypassed is the deep-standby state (`check_deepstandby_mode`). Bosch's own
`bmp5_set_osr_odr_press_config` leaves deep standby first (`set_standby_mode`) whenever it sets an ODR below
5 Hz, and its comments say deep standby resets the IIR, FIFO and out-of-range settings. Whether OSR_CONFIG
is kept is not stated. If it is not, pressure stays off and reads 0.

Everything else in the reader matches Bosch: chip ID 0x50 at 0x01, OSR_CONFIG 0x36 (8x pressure,
1x temperature, pressure on = 0x58), ODR_CONFIG 0x37 (deep standby off, 1 Hz, normal = 0xF1), temperature
0x1D to 0x1F (signed, /65536 degC), pressure 0x20 to 0x22 (unsigned, /64 Pa).

**Fix:**
1. Write 0x37 = 0xF0 first (deep standby off, standby), then wait 2.5 ms (Bosch's `BMP5_DELAY_US_STANDBY`).
2. Then write 0x36 = 0x58.
3. Then write 0x37 = 0xF1.
4. Read 0x36 and 0x37 back and raise an error if they are not 0x58 and 0xF1. A raw pressure of 0 is also
   an error.

Reason: this follows Bosch's sequence and costs four lines. Without it, a wrong pressure would first show
at TP-002 step 7.

### 4. Low: AN-002's current line still counts pull-ups on the board (ECR6-48)

**Evidence:** AN-002 "Sensor-board current" lists "pull-ups 1.4 mA with both lines low". The HAT has no
pull-ups: R3 and R4 are gone, and the Pi's 1.8 kohm pull-ups draw about 1.8 mA a line from the Pi's own
3.3 V, not through F1.

**Fix:** reword the line. The conclusion (well under 250 mA) does not change.

### 5. Low: step 4 relies on the builder's hand to keep the socket square (ECR6-49)

**Evidence:** step 4 stands the socket open side down on the bench and lays the board on it. The socket
is under the block, at one end of a 37 mm board, so the board tips towards its tongue unless it is held.
A tilted socket fights the standoff in step 5 (the step's own note).

**Fix:** in step 4, hold the socket on a spare 2 x 3 male header or a strip in a breadboard, and prop the
tongue at the same height (any flat object about the socket's height). Alternatively, accept the step as it
is: the first-unit check finds a tilt. Reason: no tool to buy, and the board then lies square by itself.

### 6. Low: the SHT40 and the BMP581 sit under a solid bar of the lid (ECR6-50)

**Evidence:** in the assembly, U2 and U4 are at x = -48 mm. The lid there is solid from x = -49 to -47 mm,
with slots at -51 to -50 and -46 to -45. The lid is 4.9 mm above the board, and the pod beside the tongue
is open. Air does reach the sensors, but not straight down through a slot.

**Fix:** accept for this build, since TP-002 compares the readings with references. At the next lid
change, move the slots so that one is over U2 and U4.

## Checked and correct

- Board outline: 37 x 21 mm. Block 18 x 21, neck 3.5 x 8, tongue 15.5 x 16, with a 1.6 mm slot. The
  edge is closed. Copper to edge 0.5 mm.
- MP1 is a 2.7 mm NPTH. With the 4.5 mm hex standoff below and a pan head about 5 mm across above, it is
  1.5 mm or more from J1 and from every top-side part.
- J1 is on the bottom side, with pin 1 square. Its pads have 1.0 mm holes and 1.7 mm rings, and the
  tails stand 1.6 mm through the board. The screw is M2.5 x 6 in the standoff's female thread: 4.4 mm
  in, against a minimum depth of 4.8 mm, so it does not bottom out.
- Supply path: header pin 1 (`+3V3_IN`), 0.5 mm track, F1 (250 mA hold), then +3V3.
  - Pins 2 and 4 have no net.
  - J2 carries +3V3, GND, SDA and SCL. A powered Qwiic device would back-feed through J2: normal for
    Qwiic, and noted only.
- Parts:
  - SGP40 pin 4 to GND, as Sensirion's pin table says ("R").
  - SGP40 VDD through 4.7 ohm with 1 uF.
  - M24C02: E0 to E2 to GND (0x50), WC to GND.
  - LED through 1 kohm.
- BMP581 fan-out: every U4 pad leaves outward on a 0.25 mm track. Vias are 0.6/0.3 mm, all outside
  the mask opening. The DRU allows 0.12 mm inside U4's courtyard only.
- Ground pour is on the block only, and the tongue carries no pour. The route audit's notes are tidy-up
  only: C7 is 4.3 mm from U5, and there are two long bottom runs.
- Base and lid STLs: no overlap with the board, the socket or the screw; distances are in the scorecard.
- The Pi is the Zero 2 W with the header fitted (ECM-0004, SC0721), so pins 1 to 6 are there to plug onto.
- Steps 4 and 5, the PDF (11 pages) and the A04 traveller (steps 4 and 5, final, first-unit check) agree.
  Step 5's "fits one way only" holds: offset by one column, the hole is 2.54 mm off the standoff and the
  screw cannot go in.
- AN-001: BMP581 -40 to 85 degC against 44 degC.
- AN-002:
  - Address 0x46 and the supply ranges are right.
  - It says VDD 1.71 V; Bosch's product page gives 1.65 V. The more cautious figure is harmless.
