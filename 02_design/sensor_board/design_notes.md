# LSN-A-0002 Sensor board: design notes

ECR-006. Written by design-agent (Claude Code), 2026-12-08, from the conversation with kc and the
datasheets below. Not reviewed by a person yet.

The design is the KiCad project in this folder (`LSN-A-0002_sensor_board.kicad_pro`). The bare PCB
is LSN-0003 rev A, the assembled board LSN-A-0002 rev A.

## Change of 2026-12-09: one sensor for each reading

The first draft (2026-12-08) carried two sensors of different makes for each reading behind an I2C
multiplexer. Before anything was ordered, kc took the redundancy out: "Yeah, I feel redundancy isn't
needed at all. Maybe we should just change the scope, have a cheaper sensor (that is on par with the
Qwiic level) to see how much scaling helps with price/size. That should be the scope of this
iteration. Do the same thing but more optimized, no change in requirements." So REQ-001 is back to its
rev B wording, and the board does what rev B's two Qwiic boards did, on one board of its own.

- **Sensors kept: SHT40 (temperature, humidity), LPS22HH (pressure), SGP40 (VOC).** The rev B BME280
  was looked at first, as the obvious "Qwiic level" part: JLCPCB has it (C92489) at 11.66 USD each,
  about what the BME688 cost, while the SHT40 and LPS22HH together are 8.08 USD (the 5-board
  prices of the 2026-12-09 quote) and are as accurate or better (SHT40 ±0.2 °C against the BME280's
  ±1 °C typical). Both were already on this board, with their footprints, paste and rotations checked.
- **Taken off:** the HDC3020 (U3), BME688 (U6), TCA9548A multiplexer (U1), their capacitors (C1, C2,
  C4, C9, C10), the multiplexer's reset pull-up (R2) and the per-channel pull-ups (R5 to R18). R3 and
  R4 stay as the one pair of bus pull-ups.
- **Reference designators of the parts that stay are kept,** so the findings, the review and these
  notes still name the right parts; the gaps (U1, U3, U6 and so on) are deliberate.
- **Outline, holes, J1, J2 and D1 did not move,** so the housing (tray, body, lid) is unchanged.
  The board's size is set by the housing, and the housing's by the Pi Zero (65 x 30 mm): fewer parts
  do not make the unit smaller. The saving is in cost (finding ECR6-21).
- **Software:** the rev B program (lsn-node) reads a BME280 at 0x77; it needs the SHT40 and LPS22HH
  drivers for rev C. `bringup.py` already reads them (TP-002).

## Board requirements (KiCad skill, section 1)

| Item | Value |
|---|---|
| Does | Carries one sensor for each reading (REQ-001: temperature and humidity, pressure, VOC), a board ID memory and a spare Qwiic port, all on one I2C bus |
| Supply | 3.3 V from the Qwiic cable (made by the Qwiic SHIM's own AP2112K regulator from the Pi's 5 V), through a 250 mA polyfuse. Draw about 6 mA |
| Interfaces | J1 Qwiic in (JST SH 4-pin, right angle, at the long edge under the deck cable slot); J2 spare Qwiic port on the same bus, at the short edge, reached through an opening in the tray |
| Size | 66 x 29 mm, 2 layers, 1.6 mm, four Ø2.2 mm holes for M2 at 59 x 22 mm (±29.5, ±11 mm from the centre); outline set by the housing (LSN-0004 Tray) |
| Fabricator | JLCPCB, Standard PCBA (the LPS22HH is Standard only; JLCPCB adds rails and fiducials), ENIG for the fine-pitch and no-lead parts, all parts on the top side, every part placed by JLCPCB (private add-on) |
| Approach | Rung 2: each sensor from the manufacturer's application circuit |
| Builder | Plugs in one cable and fits the tray screws; no soldering (REQ-008) |

## Addresses

One bus, no two devices on one address (AN-002):

| Part | Measures | Address |
|---|---|---|
| Sensirion SHT40-AD1B (U2) | temperature, humidity | 0x44 |
| ST M24C02 (U7) | board ID memory | 0x50 |
| Sensirion SGP40 (U5) | VOC | 0x59 |
| ST LPS22HH (U4) | pressure | 0x5C |
| spare Qwiic port J2 | (a sensor added later) | must keep clear of these four |

## Datasheets read (2026-12-08; the HDC3020, BME688 and TCA9548A rows are kept as the record of the first draft)

| Part | Datasheet | What it sets |
|---|---|---|
| Sensirion SGP40 | v1.2, Feb 2022 | Pins (Table 6, p7): 1 VDD, 2 VSS, 3 SDA, 4 to GND (no function), 5 VDDH, 6 SCL; die pad GND, soldered. VDD and VDDH from one supply; VDD through 4.7 ohm with 1 uF, VDDH 1 uF (Fig. 5, p8). Address 0x59 fixed. Land pattern Fig. 14, p16: pads 0.55 x 0.4, pitch 0.8, rows 2.3 apart (centre to centre), centre pad 1.25 x 1.7, chamfer 0.3 at pin 1 |
| Sensirion SHT4x | v7.3, Jun 2026 | 100 nF on VDD; SHT4x-AD1B address 0x44 fixed; no copper under the sensor except the pads (Fig. 17, p16) |
| TI HDC3020 | SNAS778D, Jul 2024 | Pins (Table 5-1, p4): 1 SDA, 2 ADDR, 3 ALERT, 4 SCL, 5 VDD, 6 RESET, 7 ADDR1, 8 GND, 9 thermal pad. ADDR, ADDR1 to GND = 0x44 (Table 7-2); ALERT left open; RESET tied to VDD; thermal pad soldered to a floating pad (p4, p36). 0.1 uF X7R on VDD (p34). No copper under it, heat sources away (p34 to 36). Land pattern DEF0008A (p42): pads 0.6 x 0.25, pitch 0.5, rows 2.3 apart, thermal pad 1.2 x 1.9. Pick-and-place nozzle 0.915 to 1.875 mm inside diameter (p41, note 4) |
| Bosch BME688 | BST-BME688-DS000-03 Rev 1.3 | Pins (Table 26, p51) as BME680; CSB to VDDIO selects I2C; SDO to GND = 0x76 (SDO must not float); 100 nF on VDD and VDDIO |
| ST LPS22HH | DocID030890 Rev 2, Feb 2019 | Pin 3 reserved, to GND; pins 8, 9 GND; CS to Vdd_IO; SA0 to GND = 0x5C; INT_DRDY left unconnected (pulling it high selects I3C only, section 7.5, p35); 100 nF per supply pin |
| TI TCA9548A | SCPS207H, Sep 2024 | RESET to VCC through a pull-up (section 7.4.1, p14); A0 to A2 straight to GND = 0x70; every channel pin to its supply through a pull-up (pin table, p3; Fig. 8-1); bypass capacitors, value not given (section 8.4.1): 100 nF + 1 uF used |
| ST M24C02-W | DS9398 Rev 8 | Pins (p2): 1 to 3 E0 to E2, 4 VSS, 5 SDA, 6 SCL, 7 WC, 8 VCC. E pins to GND = 0x50 (Table 2, p9); WC low = writes enabled (p4); 10 to 100 nF on VCC (p4) |
| Bosch BME280, ScioSense ENS160 | | Dropped: the BME280 for option B (the BME688 covers pressure); the ENS160 has no stock at JLCPCB or LCSC and JLCPCB lists it as no longer manufactured |

Copies of the PDFs were read from the makers' own sites; they are not kept in this repo.

## Parts (all from JLCPCB stock, 2026-12-08)

Every part has an OTS part number in the parts library with its LCSC number. Basic parts where
there is one; the sensors, connector and polyfuse are Extended (each adds JLCPCB's
feeder fee); the EEPROM is Extended too (its JLCPCB page, 2026-12-09; it was noted as Preferred Extended before). The JST SH connector C160404 is listed as pre-order (minimum 43, 36,518 in stock on 2026-12-09): check its lead time on the order day, or pick an in-stock SM04B-SRSS-TB listing. Stock was read on 2026-12-08 and is checked
again on the day of the order (private add-on, Parts step 3).

- 1 uF is 0805 X7R (C28323, Basic): JLCPCB has no Basic 1 uF X7R in 0603.
- The power light is red (Vf 1.6 to 2.6 V, C84256, Basic) rather than green: a green LED's 2.6 to
  3.1 V forward voltage leaves almost no headroom on a 3.3 V rail.

## Footprints and symbols

- From KiCad 10's libraries: SHT4x (DFN-4, no centre pad), LPS22HH (ST HLGA-10), SOIC-8, 0603, 0805, 1206,
  JST SH SM04B-SRSS-TB.
- Drawn from the datasheet in `LSN_sensor_board.pretty`: the
  SGP40 (DFN-6 with a chamfered die pad; copper checked again against Sensirion's Fig. 14 on 2026-12-09, which matches).
  Paste on the centre pad follows Sensirion's stencil: 1.05 x 1.5 mm (Fig. 14, paste margin -0.1 mm).
  Pin numbers checked against the datasheet top views. (The first draft's HDC3020 footprint stays in the
  library, unused.)
- Symbols drawn in `LSN_sensor_board.kicad_sym` with the I2C pins on the left, ties to VDD at the
  top right and ties to GND at the bottom right, so every sensor block reads the same way:
  SGP40, LPS22HH and a Qwiic connector (the first draft's HDC3020 and BME688 symbols stay in the library, unused) (pin 1 GND, 2 3.3 V, 3 SDA, 4 SCL).

## Choices and reasons

- **One bus, no multiplexer.** A sensor that holds the bus stops every reading until it is cleared, as in
  rev B (RISK-015). One 4.7 kohm pull-up pair (R3, R4), as a Qwiic board carries; with the Pi's own
  1.8 kohm the bus sees about 1.3 kohm.
- **Address pins tied hard,** never left floating (LPS22HH SA0, M24C02 E0 to E2).
- **No reverse-polarity part.** The Qwiic connector is keyed, and a series diode would drop
  0.3 V from a 3.3 V rail. A polyfuse (250 mA hold) protects the Qwiic SHIM's 3.3 V regulator (AP2112K, 600 mA) from a
  fault on the board or on whatever is plugged into J2.
- **Heat (RISK-016):** the heated VOC sensor (SGP40) is alone at one end of the board and the
  temperature, humidity and pressure sensors at the other, about 38 mm apart, with a slot cut through
  the board between them from the top edge, leaving a bridge at the bottom for the tracks. No copper
  pour within 2.5 mm of the SHT40 (its datasheet).
- **ID memory:** the bring-up tool writes the board serial number and revision once; WC is tied
  low, so writes are always enabled (simplest; the data can be rewritten by the same tool).

## Layout and checks (2026-12-08, updated 2026-12-09)

- **Placement** by hand, block by block (connectors at the left, then the temperature, humidity and
  pressure sensors and the ID memory, and the VOC sensor at the right of the slot). Taking the second sensors
  off (2026-12-09) left every kept part where it was, so the outline, the holes, J1, J2 and D1 did not move
  and the housing did not change.
- **Routing:** first by a router script the agent wrote (power and ground first, then the I2C channels, with
  rip-up and reroute). For one sensor per reading the board was not routed again: the router could not finish
  it in a run that kept within the computer's memory. Instead the routed first draft was trimmed by a
  script: the parts taken off went, with every track and via that then led nowhere, and the channel tracks
  that met at the multiplexer's pads were joined into one bus where the chip was (SDA on the top layer, SCL
  through three vias to the bottom). Every other track is the first draft's routing, which the independent
  review read. The KiCad skill asks for Freerouting; it is not installed here (no Java), so this
  routing is open as finding ECR6-7. Fine-pitch parts (LPS22HH) use 0.25 mm tracks into their pads; the rule
  file allows 0.12 mm clearance inside U4's courtyard only (ECR6-6). The SHT40's keep-out under its body is kept.
- **Silkscreen:** board labels only (PN and revision, test points, the two connectors); reference designators
  are on the fabrication layer, since JLCPCB places from the CPL file. Moving the passives' outline from the
  silkscreen to the fabrication layer makes DRC list 15 "footprint does not match the library" warnings; they
  are expected and are the only DRC items.
- **KiCad's checks, final board (2026-12-09, one sensor per reading):** DRC 0 errors, 0 unconnected,
  schematic parity clean; ERC 0 errors, 0 warnings. Routing audit:
  `fab/LSN-A-0002_rev_A/LSN-A-0002_route_audit_rev_A.txt` (style flags carried over from the first draft; the
  +3V3 runs on the bottom layer are the ones that matter, ECR6-7). C11, the ID memory's 100 nF, is 6.4 mm from
  U7's supply pin, where the first draft had it; an EEPROM on a 400 kHz bus does not need it closer.
- **Connectors (KiCad skill, Layout 4, playbook main 2026-12-09):** `pcb_connector_check.py`: J1's plug enters
  from the board's long edge and J2's from its short edge, each 1.5 mm from the edge, with no part in the plug's
  path; no flags. The cable W1 (Adafruit 4210) is a Qwiic/STEMMA QT cable wired pin 1 to pin 1, and J1 has the
  SHIM's pin order (1 GND, 2 3.3 V, 3 SDA, 4 SCL; SparkFun Qwiic_Pi_SHIM.sch), so a straight cable is right on every
  pin. `cable_check.py` needs both boards in KiCad and the SHIM is SparkFun's, so this was checked by hand. A cable
  wired pin 1 to pin 4 would put 3.3 V on SDA; Qwiic cables are not made that way, and the cable is bought, not
  made (REQ-008).
- **Independent pre-fab audit (2026-12-09):** a fresh agent session that did not design the board,
  `02_design/reviews/ECR-006_independent_review.md` (copied into the release folder); findings ECR6-12 to ECR6-20.
  Fixed from it: paste on the SGP40 and HDC3020 centre pads, ENIG, Standard PCBA, these notes' supply source.
  It reviewed the first draft (two sensors per reading); the one-sensor board has not had a review of its own
  (finding ECR6-23).
- **3D model:** `kicad-cli pcb export step --subst-models`; Fusion design LSN-A-0002 Sensor board v4 is the
  first draft's export and has not been replaced with the one-sensor board yet (ECR6-23). The outline, holes and
  connectors are the same, so the housing is not affected. Parts without a KiCad 3D model (the SHT40 and SGP40
  packages) are missing or
  approximate in it (unconfirmed); the outline and the mounting holes are the board's.
