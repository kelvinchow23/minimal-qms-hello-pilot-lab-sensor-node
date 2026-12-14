# LSN-A-0002 sensor board, rev A: pre-fab audit

| | |
|---|---|
| Board | LSN-A-0002 sensor board (assembled), bare PCB LSN-0003 rev A; 37.1 x 21.1 mm, 2 layers, 1.6 mm |
| Date | 2026-12-14 |
| Reviewer | Claude (AI agent, an independent session; it did not design the board) |
| Files audited | `LSN-A-0002_sensor_board.kicad_pcb` as saved 2026-12-14 01:06 (SHA-256 `698d0c7b855d...`), the four `.kicad_sch` sheets, `.kicad_pro`, `.kicad_dru` (`0047d4dd87cf...`), `bom.csv`, `jlc_rotations.csv`, and `fab/LSN-A-0002_rev_A/` (JLC BOM, CPL `41ae278dff9e...`, Gerbers, drill files, zip). Branch `ecr/006-stacked-sensor-pcb` at `25fd4d2` plus the uncommitted working tree. Files changed after 01:06 were not audited. |
| Method | Public `kicad-design` skill (branch `kicad-design/ai-routing-lessons`), "What makes a board good" and section 5, with the JLCPCB add-on. KiCad 10.0.3: `kicad-cli sch erc --severity-all`; `kicad-cli pcb drc --schematic-parity --severity-all`, then again with `--refill-zones` on a scratch copy; `pcb_route_audit.py --critical "I2C_*,SGP40_VDD" --drc --power-min 0.25`; pcbnew Python scripts that measure pads, tracks under parts, via-to-pad and copper-to-edge distances, zone fills and decoupling paths; netlist export, walked pin by pin; Gerbers and drill files regenerated and compared by coordinates with the committed set; 3D renders and copper plots made for this audit. The design notes, `routing/`, `02_design/reviews/` and the earlier HAT review were not read before the findings below were written. |

Datasheets used (cited by page below):
- [BMP581] Bosch Sensortec BST-BMP581-DS004-13 (2023).
- [SHT4x] Sensirion SHT4x datasheet, version 7.3, June 2026.
- [SGP40] Sensirion SGP40 datasheet, version 1.2, February 2022.
- [M24C02] STMicroelectronics M24C01/02-W, DS9398 rev 8, July 2023.
- [F1] TECHFUSE nSMD025-24V: LCSC listing C70069 (hold 250 mA, trip 500 mA, R 0.35 ohm, R1max 2.5 ohm, -40 to 85 °C). The maker's PDF could not be downloaded; distributor data only.
- [Pi] Raspberry Pi documentation, "Raspberry Pi hardware", sections "40-pin GPIO header" and "Pin functions": pin 1 = 3V3, 2 and 4 = 5 V, 3 = GPIO2/SDA, 5 = GPIO3/SCL, 6 = GND; GPIO2 and GPIO3 have fixed 1.8 kohm pull-ups to 3.3 V.
- J2's pinout was checked against SparkFun's Qwiic convention and KiCad's JST SH footprint; JST's own catalogue PDF could not be read as text.

## Scorecard

| Tier | Result | Numbers |
|---|---|---|
| 1. Correct | **Pass** | ERC: 0 errors, 0 warnings, no exclusions (four checks ignored by KiCad's defaults: single global label, four-way junction, SPICE model, footprint filters). Schematic parity: 0 issues. Netlist: every pin of U2, U4, U5 and U7 matches its datasheet (see "Checked and correct"). Footprint pinouts of U2, U4, U5, U7 match the datasheets; one land-pattern size deviation on U4 (L2). |
| 2. Within physical limits | **Pass** | No part dissipates more than 0.25 W: SGP40 about 10 mW (3.0 mA max at 3.3 V, [SGP40] p5 Table 2); SHT40 heater 200 mW only when commanded, 1 s pulses, at most 10 % duty ([SHT4x] p14 sec. 4.9); LED and R1 about 2 mW each; F1 under 0.1 mW. Worst-case board current about 90 mA (SHT40 heater 75 mA peak plus about 10 mA of sensors and LED); 0.25 mm 1 oz external track carries about 0.87 A at 10 °C rise (IPC-2221). Decoupling: 6 capacitors, median 1.9 mm, worst 3.0 mm from their pins (audit limit 4 mm). Drop across F1 at 90 mA, R1max 2.5 ohm: 0.23 V, inside the 0.3 V margin the sensors allow on their I2C pins. |
| 3. Makeable | **Open** (H1) | DRC: 0 errors, 0 unconnected items, 14 warnings, all `lib_footprint_mismatch` (local overrides: zone-connection settings on J1 and J2, reference text moved to F.Fab; pads identical to the library on every library footprint). Zones: refilled with `--refill-zones`, identical to the saved fill (F.Cu 244.3 mm2, B.Cu 301.1 mm2, one island each). Gerbers and drill files match the board (only differences: drill marks and plot options). CPL positions and rotations match the board. Via-to-pad: smallest 0.225 mm (rule 0.20). Thermal reliefs on all six J1 pads. JLCPCB placement preview not done for this placement, and U4's orientation is unresolved: H1. Stock not checked (day-of-order check, add-on Parts 3). |
| 4. Testable | **Pass, with a gap** (L3) | Test points on +3V3, GND, SDA and SCL, labelled; power LED D1. No reference designators on the silkscreen. |
| 5. Drawn with care | **Pass** | Routing audit: 0 flags (no off-angle tracks, acute corners, tracks that double back or vias that change no layer); tidy-up only: 1 short jog, 2 redundant vertices. 175 segments, 27 vias (all 0.6/0.3 mm), bottom layer 39 % of track. |
| 6. Works | Not yet | Bring-up after the build. |

| Requirement | Result | Evidence |
|---|---|---|
| REQ-001 four quantities | Pass by design | SHT40 (T, RH), BMP581 (pressure), SGP40 (VOC) wired to I2C1 at 0x44, 0x46, 0x59; EEPROM at 0x50; no address clash. |
| REQ-003 response; pressure within ±5 hPa | Pass by design | BMP581 absolute accuracy ±0.75 hPa over 300 to 1100 hPa, -40 to 85 °C, including solder drift ([BMP581] p9 Table 1). SHT40 and SGP40 on the tongue, off the Pi, open to air. |
| REQ-006 15 to 35 °C, 20 to 80 %RH | Pass by analysis | Operating ranges: BMP581 -40 to 85 °C ([BMP581] p2), SHT40 -40 to 125 °C ([SHT4x] p1), SGP40 -20 to 55 °C ([SGP40] p7 Table 5), M24C02 -40 to 85 °C ([M24C02] p1), F1 -40 to 85 °C. |
| REQ-007 unit within 100 x 50 x 50 mm | Not checked here | Needs the board STEP in the Fusion assembly. Note: U4 and U5 have no 3D model, so they are missing from the board STEP (0.8 mm tall, unlikely to matter). |
| REQ-008 only through-hole hand soldering | Pass by design | J1 is the only part not in the JLCPCB files; all 15 SMD parts are in the JLC BOM and CPL. |
| REQ-015 | Not applicable to the board | |

## Findings

### Critical

None.

### High

**H1. U2, U4 and U5 orientation for JLCPCB assembly is not confirmed for this placement; U4's is contradictory. A part placed 180° round kills the whole board.**
- Reference: U4 (BMP581), U2 (SHT40), U5 (SGP40); also D1 (polarity) and J2.
- Evidence: `jlc_rotations.csv` records a preview check (2026-12-10) for U7 and U4 only, and for U4 it records that JLCPCB's model shows its pin-1 dot at the board's pin-1 corner (top right) and also a "1" and a corner triangle at the top left. Since that check, C7, F1, R19 and U7 have moved (CPL in the working tree against `HEAD`), so the preview has to be done again anyway. The U4 land pattern has two pads on the top and bottom rows and three on each side, so a 90° error cannot fit; 0° and 180° both fit, so the preview pads alone do not prove it. The conflicting marks on JLCPCB's model (a top-left "1" matches Bosch's bottom-view drawing, [BMP581] p46 Fig. 23) suggest the model was drawn from the bottom view.
- What a 180° error does, from the netlist: U4 rotated puts VSS (pin 9) on the I2C_SDA pad and VDD (pin 10) on a GND pad: SDA is held low and every sensor on the bus is lost. U5 rotated puts VDD on GND and VSS on +3V3 (supply reversed through the part); U2 rotated puts VDD on I2C_SDA and VSS on I2C_SCL.
- Datasheet: [BMP581] p46 Fig. 23 (top view: pin 1 VDDIO top row, right; pin 2 SCK top row, left; pin-1 corner top right) and Table 28; [SHT4x] p17 Fig. 18 (pin 1 SDA top left); [SGP40] p15 sec. 5.1 and p16 Fig. 14 (pin 1 top left, die-pad chamfer at pin 1).
- Fix: before paying, check each part in JLCPCB's placement preview against this table (board top view, footprint as placed), and record the result with the date in `jlc_rotations.csv`:

  | Ref | CPL rotation | Pin 1 must be at | How to recognise it |
  |---|---|---|---|
  | U4 | 0 | (84.75, 105.21): top row, right-hand pad | pin-1 corner top right (silkscreen dot); 2 pads top and bottom, 3 each side |
  | U2 | 0 | (83.80, 113.10): top left | SHT40 laser dot top left |
  | U5 | 0 | (91.45, 109.20): top left | die-pad chamfer top left; laser dot top left |
  | U7 | 270 (0 + JLC correction -90) | (108.53, 109.70): top left | SOIC dot top left |
  | D1 | 0 | cathode, pad 1, left (102.06, 111.20) | cathode mark left |
  | J2 | 0 | pin 1 (GND) left (112.50, 115.73) | contacts toward board centre, opening toward bottom edge |

  For U4, because JLCPCB's own model is ambiguous, set "Confirm Parts Placement" at the order and state in the confirmation that U4's pin 1 (VDDIO) is at the top-right corner as in Bosch's top view. This costs the order a few hours (add-on, "Getting boards fast"); a wrong U4 costs the build.

### Medium

None.

### Low

**L1. BMP581 INT is tied to GND, so the software must never enable the interrupt.**
- Reference: U4 pin 7 (INT) on GND.
- Evidence: netlist, `U4.7(INT) : GND`.
- Datasheet: [BMP581] p46 Table 28 note a ("GND connection is allowed, as long as the IRQ pin is not activated") and sec. 6.2 (INT_CONFIG.int_en must stay disabled); INT_CONFIG register p52 to 53. An enabled interrupt in push-pull mode (int_od = 0) drives its output into ground.
- Fix: no board change. Add a line to the lsn-node software requirements or driver configuration: do not set INT_CONFIG.int_en on the BMP581 (address 0x46); check any third-party driver used.

**L2. BMP581 land pads are 50 µm longer outward than Bosch's land pattern, although the footprint says it is drawn from it.**
- Reference: `LSN_sensor_board.pretty/Bosch_LGA-10_2x2mm_P0.5mm_BMP581`, all ten pads.
- Evidence: footprint pads 0.375 x 0.3 mm centred 0.7875 mm from the part centre (pad edges 0.600 to 0.975 mm). Bosch: device pads 0.275 x 0.25 mm on 1.525 mm row spacing (centres 0.7625 mm), land = device pad + 25 µm each side, so 0.325 x 0.3 mm centred 0.7625 mm (edges 0.600 to 0.925 mm).
- Datasheet: [BMP581] p68 Fig. 30, p69 sec. 8.2 and Fig. 32; p71 sec. 8.4.2 ("avoid excess solder paste"). Pad gap is unchanged (0.2 mm, Bosch minimum 200 µm).
- Fix: set the pads to 0.325 x 0.3 mm at ±0.7625 mm, or keep them and reduce the paste aperture to that size; or record why the longer pad was chosen. Low risk either way.

**L3. No reference designators on the silkscreen.**
- Reference: all 21 footprints; references are on F.Fab / B.Fab only, 0.5 mm high.
- Evidence: pcbnew dump; F.Silkscreen holds only `3V3`, `GND`, `SDA`, `SCL`; B.Silkscreen holds `LSN-0003 rev A`. Also no "Pi pin 1" or J2 ("Qwiic") label.
- Pass mark: skill Layout step 17 and tier 4 (labelled connectors, every reference designator beside its part).
- Fix: put references back on F.Silkscreen where they fit at 1.0 mm (the main board has room for C11, D1, F1, J2, R1, U7; the tongue is tight), or decide to rely on a printed assembly drawing from F.Fab for bring-up and write that down.

**L4. Design rules: board-edge clearance is 0.2 mm, the U4 relaxed rule is stale, and the power nets have no width rule.**
- Evidence:
  - Board Setup sets copper-to-edge 0.5 mm, but the `.kicad_dru` rule "JLC copper to board edge (routed)" (0.20 mm, no condition) overrides it. Result: both GND pours stop 0.20 mm from the edge, three vias are 0.30 mm and five bottom GND tracks 0.33 to 0.38 mm from it (18 items under 0.5 mm). JLCPCB adds tooling rails for Standard PCBA (`bom.csv` A1 notes); on this outline that means routed tabs, and the pour comes within 0.2 mm of the break-off points.
  - Rule "LSN: BMP581 fine pitch" (0.12 mm clearance near U4) describes a fan-out between corner pads that no longer exists: with the rule removed, DRC finds no clearance violation at U4. Left in, it would hide a future 0.12 mm gap there.
  - Net class `Power` covers `+3V3_IN` only; `+3V3`, `SGP40_VDD` and `GND` are in Default (0.25 mm), and no `track_width` rule enforces any power width (skill Layout 3, Pre-fab audit 3). At about 90 mA, 0.25 mm is ample, so this is a record-keeping gap, not an electrical one.
- Fix: set the pour edge clearance to 0.5 mm (zone property, or a conditioned edge rule for zones) and move the three GND vias at x = 117.4 inward; delete the U4 rule; either add `+3V3` and `GND` to a power class with a `track_width` rule or note in the design that 0.25 mm is the power width by calculation.

**L5. Order and hand-soldering must not wash the sensors.**
- Reference: U2, U5 (open-cavity sensors); J1 soldered by hand next to them on the same board.
- Datasheet: [SGP40] p16 sec. 5.4 ("Board wash and ultrasonic cleaning should be avoided"); [SHT4x] p15 sec. 5.1 (open-cavity package). JLCPCB uses no-clean flux and offers board cleaning as a paid option.
- Fix: leave JLCPCB's board-cleaning option unticked; in the assembly instructions, solder J1 with no-clean flux and do not clean the board with solvent afterwards.

### New against earlier records

Read after the findings above were written: `design_notes.md`, `02_design/reviews/findings.csv` and `LSN-A-0002_hat_review_rev_A.md`.

| Finding | New? |
|---|---|
| H1 | Partly. U4's conflicting pin-1 marks and "Confirm Parts Placement" are ECR6-40. New: the placement changed after the 2026-12-10 preview (C7, F1, R19, U7), and U2, U5, D1 and J2 have no recorded check; the pin-1 table. |
| L1 | Known as ECR6-45 (open; it proposed leaving INT unconnected, without the datasheet). New: Bosch's datasheet allows INT to GND with int_en disabled (p46), so the board can stay as it is and the action moves to the software. |
| L2 | New as a finding. The HAT review noted the pad size against SparkFun's land pattern but not against Bosch's Fig. 32. |
| L3 | Known as a design decision (`design_notes.md`, "Silkscreen": references on the fabrication layer because JLCPCB places from the CPL); never put to kc as a finding. |
| L4 | New. The HAT review's "copper to edge 0.5 mm" no longer holds (pours at 0.2 mm). ECR6-52 keeps the U4 rule "for tracks"; no track now needs it. Power net class not raised before. |
| L5 | New. |

## Checked and correct

- **Pi header J1.** Pads land on Pi pins 1 to 6 with the board's top-left corner at the Pi's: pin 1 (3V3) at (8.37, 4.77) mm from the Pi corner, even pins on the board-edge row, MP1 on the Pi's (3.5, 3.5) mounting hole. Pin 1 → +3V3_IN, 3 → I2C_SDA, 5 → I2C_SCL, 6 → GND; 2 and 4 (Pi 5 V) on isolated pads with copper keep-outs. Socket on the bottom (KiCad's socket footprint, flipped, so pin positions are as seen from above). Pi pins 7 and 8 sit under the board with about 2.7 mm of air below it. Drill 1.0 mm for 0.64 mm square tails; thermal reliefs on every pad.
- **Power entry.** Pi 3V3 → F1 (250 mA hold, 24 V) → +3V3; no reverse-polarity part (the supply comes keyed from the Pi header and MP1); LED D1 at about 1.3 mA through 1 kohm, cathode (pad 1) to GND. +3V3_IN track 0.5 mm.
- **U4 BMP581** ([BMP581] p46 to 48): VDD and VDDIO on +3V3 with 100 nF each (C5 1.7 mm, C6 2.3 mm from their pins); all three VSS to GND; CSB to VDDIO for I2C (p31, p48); SDO to GND gives 0x46 (p38); INT to GND allowed (L1). Footprint pin numbering and pin-1 corner match Fig. 23 top view. One mask opening 2.04 mm square (body + 20 µm a side, p69); inside it, every track leaves its pad straight outward and only by 0.02 to 0.05 mm before the opening's edge; no track between pads, no via in or under it (nearest via 0.39 mm from pad 3, outside the opening); smallest copper gap inside it is the pad-to-pad 0.20 mm.
- **U2 SHT40** ([SHT4x] p16 to 17): pins 1 SDA, 2 SCL, 3 VDD, 4 VSS; land pattern 0.5 x 0.3 mm on 1.4 x 0.8 mm centres matches Fig. 17; no central pad and no copper under the body (no pour on the tongue, keep-out "No pour: U2"); C3 100 nF 1.8 mm from VDD.
- **U5 SGP40** ([SGP40] p7 to 8, p16): VDD through R19 4.7 ohm with C7 1 µF (the datasheet's RC); VDDH on +3V3 with C8 1 µF; pin 4 and die pad to GND; land pattern (pads 0.55 x 0.4 on 2.3 mm, die pad 1.25 x 1.7 with 0.3 mm chamfer, paste 1.05 wide) matches Fig. 14. R19 is C23164 = 4.7 ohm (LCSC).
- **U7 M24C02-W** ([M24C02] p4): E0 to E2 and WC to GND (address 0x50, writes enabled), VCC 2.5 to 5.5 V on 3.3 V, C11 100 nF 3.0 mm from VCC.
- **I2C pull-ups.** None on the board; the Pi's 1.8 kohm pull-ups serve, inside SHT4x's minimum of 390 ohm above 2 V ([SHT4x] p9 Table 4). Addresses 0x44, 0x46, 0x50, 0x59 do not clash.
- **J2 Qwiic.** Pin 1 GND, 2 +3V3, 3 SDA, 4 SCL (SparkFun Qwiic order); +3V3 is behind F1, so a short on a Qwiic cable trips F1, not the Pi.
- **Thermal separation.** The tongue (x 81 to 96.5 mm) lies beyond the Pi's edge and joins the main board through an 8 mm neck with no pour on either layer; only 0.25 mm tracks cross it. A 1.6 mm slot from the bottom edge separates U2 (and U4) from U5: the direct path from the SGP40 to the SHT40 crosses the slot, so heat goes about 14 mm round its end. With about 10 mW from the SGP40, the conducted rise at the SHT40 is well under 0.1 °C. The hot parts on the board (none above 3 mW) sit on the main board.
- **Manufacturability against the rule file and add-on.** DRC clean against the JLCPCB rules; vias 0.6/0.3 mm, tented on both sides (board setup); slot 1.6 mm wide (non-plated minimum 1.0 mm); inside corners 0.5 mm radius; silkscreen text 1.0 mm high, 0.15 mm stroke; Edge.Cuts closed. Track widths: 0.25 mm signals and power, 0.2 mm on one SCL run, 0.5 mm +3V3_IN.
- **Assembly files.** JLC BOM: 11 lines, LCSC numbers match `bom.csv` and the schematic's LCSC fields; C2848306 is SHT40-AD1B-R3 and C2874215 is SGP40-D-R4 (JLCPCB and LCSC listings). CPL: 15 parts, every SMD part on the top side; J1, the test points and MP1 rightly left out. U7's -90° correction matches the usual correction for KiCad SOIC-8 at JLCPCB.
- **Not checked:** stock on the day of the order (add-on Parts 3); the board STEP in the Fusion assembly (REQ-007, Layout 1); the schematic PDF's drawing quality; a third-party DFM checker (kicad-happy `analyze_pcb.py` is not installed).
