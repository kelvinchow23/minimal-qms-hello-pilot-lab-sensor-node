# LSN rev C: independent pre-release review (ECR-006)

> **Superseded in part, 2026-12-09.** This review read the first draft, with two sensors for each reading
> behind a multiplexer. Before anything was ordered, kc took the second sensors off. The one-sensor board
> keeps the first draft's placement and most of its routing, but it has not had a review of its own
> (finding ECR6-23). Findings about the HDC3020, BME688 and TCA9548A no longer apply.

Reviewer: a fresh agent session (Claude Code) that did not do the design, 2026-12-09. I reviewed
commit 805b89a (`ecr/006-stacked-sensor-pcb`). Method: kicad-design skill, section 5. I worked from the
files and the makers' data. I read `design_notes.md` and `findings.csv` only after my own list was
finished; the comparison is at the end.

Sources:
- **TI datasheets:** read in TI's HTML viewer: HDC3020 SNAS778D, TCA9548A SCPS207H.
- **Sensirion, ST and Bosch:** these publish only PDFs, and I downloaded none. The pins of those parts
  were checked against:
  - KiCad 10's own symbols and footprints;
  - the makers' driver code on GitHub (ST lps22hh-pid, Bosch BME68x_SensorAPI, Sensirion arduino
    drivers);
  - the open reference designs of Adafruit (SGP40, SHT40, LPS22, BME680) and SparkFun (BME688,
    Qwiic SHIM);
  - Bosch's and ST's community knowledge-base pages.
- **JLCPCB:** part pages read on 2026-12-09.

Where only a PDF holds the answer, this report says so.

Nothing in the repo was changed. Nothing was committed, uploaded or installed. Scratch work is in the
session scratchpad.

## Scorecard

### Tiers (KiCad skill, "What makes a board good")

| Tier | Result | Numbers |
|---|---|---|
| 1. Correct | **Pass** | ERC 0 errors, 0 warnings (4 check types ignored in the project: single global label, four-way junction, SPICE, footprint filter). DRC with parity: 0 errors, 0 unconnected, 0 parity issues. Every IC pin walked against its datasheet or reference design: no wrong pin, rail, strap or polarity found. Not confirmed in the maker's PDF: the SGP40 land pattern (M5). |
| 2. Within physical limits | **Pass** | About 20 mA normal draw; at most about 120 mA if the HDC3020 heater is used (TI §8.3: up to 100 mA). 0.25 mm and 0.5 mm tracks are ample. No part dissipates more than 0.25 W. Every IC has its decoupling. The audit flags 4 capacitors at 3.5 to 4.8 mm from a pin (C2 is bulk; C11 serves U7 at 3.9 mm). |
| 3. Makeable | **Not yet** | DRC clean. All 16 LCSC numbers match their MPNs and are in stock, but the JST connector is on pre-order. Economic PCBA is not possible (H1/M1). HASL is used where the add-on asks for ENIG (H2). The CPL has no rotation corrections and the JLCPCB placement preview has not been checked (H1). |
| 4. Testable | **Pass** | Test points on +3V3, GND, upstream SDA and SCL; power LED; J1 and J2 labelled; the PN and revision are on the silkscreen. Reference designators are on the fab layer only (L2). |
| 5. Drawn with care | **Fail** | Routing audit: 3 acute corners, 5 tracks that double back, 2 jogs, 10 redundant vertices, 6 long bottom-layer runs (three +3V3 runs of 16 to 23 mm). The agent wrote its own router (ECR6-7, open). Tracks join the unconnected J1 and J2 mounting pads (L4). |
| 6. Works | **Not yet** | No board built. |

Other checks:
- Zones are not stale: refilled, both GND pours have the same area as committed.
- The released Gerbers match the board: copper, mask, paste and outline geometry are identical on
  re-export, and the zip matches the folder. Only the silkscreen file differs (261 lines, not traced).
- The 35 DRC "footprint does not match library" warnings have pads identical to the library. The design
  notes give the reason: the silkscreen outlines were moved to the fab layer.
- The DFM checker kicad-happy is not installed, so it was not run.

### Board requirements (from the design notes' table)

| Requirement | Result | Evidence |
|---|---|---|
| Two makes per quantity, one sensor per mux channel, ID memory, spare port | Pass | Netlist: ch0 LPS22HH 0x5C, ch1 SHT40 0x44, ch2 J2, ch3 HDC3020 0x44, ch4 BME688 0x76, ch5 SGP40 0x59, ch6 M24C02 0x50, ch7 pull-ups only. Mux at 0x70. No address clashes within a channel. |
| 3.3 V from the Qwiic cable through a 250 mA polyfuse | Pass, but the notes are wrong (L10) | F1 is nSMD025-24V (C70069): 250 mA hold, 500 mA trip, 24 V, R1max 2.5 Ω, so at most about 60 mV drop at 25 mA. The SHIM's 3.3 V comes from its own AP2112K regulator fed from the Pi's 5 V, not from the Pi's 3V3 rail. |
| J1 and J2 Qwiic pinout | Pass | J1 and J2 are pin 1 GND, 2 3.3 V, 3 SDA, 4 SCL. This matches sparkfun.com/qwiic and the SHIM's own schematic (Qwiic_Pi_SHIM.sch: J1 pin 1 GND to pin 4 SCL). |
| 66 x 29 mm, holes at 59 x 22 mm | Pass | Edge.Cuts 66.0 x 29.0. MP2 and MP3 land on the tray inserts at (29.5, 11) and (-29.5, -11) in the assembly STEP. MP1 and MP4 sit on solid rest posts. |
| JLCPCB Economic PCBA, top side | **Fail** | U4 LPS22HHTR and U6 BME688 are "PCBA Type: Standard Only" on their JLCPCB part pages (H1). |
| Rung 2 (makers' application circuits) | Pass | See "Checked and correct". |
| No soldering by the builder (REQ-008) | Pass | All parts are SMD and placed by JLCPCB. The builder plugs in one cable and fits two screws. |

## Findings

### Critical

None found.

### High

**H1. The JLCPCB placement file (CPL) has no rotation corrections, and the placement preview has not been
checked.**
- **Part:** `fab/LSN-A-0002_rev_A/LSN-A-0002_jlc_cpl_rev_A.csv`; all polarized and IC parts.
- **Evidence:**
  - Every rotation in the CPL is the raw KiCad footprint angle (U1 to U7 at 0, J2 at 270, D1 at 180).
  - The private add-on says to export with kicad-jlcpcb-tools or Fabrication-Toolkit, which apply a
    rotation table, and to put corrections in the plugin's rotation field.
  - The skill (Ordering 1) says to check rotation and pin 1 of every IC and polarized part in the
    fabricator's preview.
  - JLCPCB's library orientation often differs from KiCad's, commonly for TSSOP, SOIC, JST SH and LED
    0805. I could not see JLCPCB's preview (that needs an upload), so this is unverified, not a known
    error.
- **Fix:**
  - Before paying, open JLCPCB's placement preview and check, part by part: U1 TSSOP-24, U7 SOIC-8,
    U2 to U6 (pin-1 corner against the footprint dot), D1 (cathode is pad 1, the GND end), and J1 and J2
    (the opening faces the board edge).
  - Put each correction in the exported CPL only, never in the footprints (skill, Releasing 4).
  - Record the checked rotations in the A02 README.

**H2. Surface finish is HASL, but the board has 0.5 mm-pitch land-grid and no-lead parts.**
- **Part:** `bom.csv` line A1 says "HASL lead-free". The parts concerned are U4 (HLGA-10, 0.5 mm), U3
  (WSON-8, 0.5 mm), U6 (LGA-8), U2 (DFN-4) and U5 (DFN-6).
- **Evidence:**
  - The private add-on says: "HASL lead-free (ENIG where there are fine-pitch parts or castellated
    edges)".
  - HASL pads are domed and uneven. LGA joints under the body cannot be inspected or reworked by hand.
  - JLCPCB rates U4 "Assembly Difficulty: High".
- **Fix:** order ENIG and change the A1 description in `bom.csv` and in the A01 BOM.

### Medium

**M1. Economic PCBA is not available, and the connector is on pre-order.**
- **Parts:** U4 C2827824 and U6 C3664478; J1 and J2 C160404.
- **Evidence:**
  - JLCPCB part pages (2026-12-09): U4 and U6 are "PCBA Type: Standard Only".
  - C160404 is listed as "Pre-order", minimum 43. Stock is 36,518, but no available-order quantity is
    shown.
  - The design notes, `bom.csv` A1 and the add-on default all assume Economic PCBA.
- **Fix:**
  - Re-quote as Standard PCBA. It needs tooling rails and fiducials: let JLCPCB add them (add-on,
    Assembly service).
  - Update the A1 note and the design notes.
  - Check C160404's lead time on the order day, or pick an in-stock SM04B-SRSS-TB listing.
  - Minor: the design notes call C7562 "Preferred Extended (no fee)", but its JLCPCB page shows
    Extended.

**M2. The insert iron clears the tray's sensor-board bosses by 0.1 mm, using the instruction's own tool
size.**
- **Part:** LSN-0004 Tray, the two M2 bosses at (±29.5, ±11). Step 3 of the assembly instructions.
- **Evidence:**
  - Measured on `LSN-0004_tray_rev_A.stl`: boss axis to the end wall's inner face is 4.6 mm. The wall
    rim is 8 mm above the boss top.
  - The instruction says the tool is "at most 9 mm wide over the 20 mm above the tip", which is a
    4.5 mm radius. That leaves 0.1 mm against the 2 mm heat margin (design-for-x, Tool access 3).
  - If the iron has a Ø6 tip that reaches about 19 mm, the heater tube stays above the rim and the tip
    clears by about 1.4 mm. That is still under 2 mm.
  - The body's Pi bosses are 5.1 mm from the end walls (0.6 mm clear). This matches what B001 built
    without damage (B001-C2).
  - Step 3's check, unlike step 2's, does not look at the walls.
  - The board holes cannot move (59 mm pitch in a 68.2 mm bay).
- **Fix:** add a care note and "end walls not melted or marked" to step 3 and its traveller line. Better,
  confirm the iron's tip reach and diameter and record them with the tool, as the skill asks. The
  alternative is to press the M2 inserts before the walls are in reach, which this one-piece tray does
  not allow.

**M3. Step 8 needs the stack turned over, and nothing holds the tray to the body while that happens.**
- **Part:** assembly instructions step 8; LSN-0004 and LSN-0005.
- **Evidence:**
  - The H3 screws go "up through the tray", so their heads are on the underside. The step does not
    say to turn the unit over, what it then rests on, or how the loose tray is held.
  - The tray's top (z 0) and the body's underside (z 0) are both flat. Neither STL has a lip or
    spigot, so the body has no location on the tray until the screws are in (design-for-assembly 1
    and 4).
  - The cable is plugged into J1 across the joint at this point, so it can be pinched or pulled.
- **Fix:**
  - Write the turn-over into step 8: "hold tray and body together, turn the unit onto the body's open
    rim, fit the 3 screws".
  - At the next housing change, consider a 1 mm locating lip on the tray rim.

**M4. AN-001 (operating environment) and AN-002 (capability) in A03 rev C still describe the rev B
parts.**
- **Part:** `LSN-A-0001-A03_test_rev_C.pdf`, pages 2 and 3.
- **Evidence:**
  - AN-001's rating table lists the BME280 (ECM-0001), the SGP40 breakout (ECM-0002) and housing
    LSN-0001/0002, all from rev B. It has no row for the SHT40, HDC3020, LPS22HH, BME688, TCA9548A,
    M24C02, F1, the bare PCB, or LSN-0004/5/6.
  - AN-002's address and power rows cover only the BME280 and SGP40, not the multiplexer channels.
  - REQ-006 is verified by analysis, so rev C has no valid analysis for it.
  - From the datasheets I read: all new parts are rated at least -40 to 85 °C. The SGP40 remains the
    limiting part (-10 to 50 °C). A corrected AN-001 should pass.
- **Fix:** regenerate AN-001 and AN-002 for the rev C parts, the stacked housing and the TP-002
  channel/address plan.

**M5. The SGP40 land pattern could not be confirmed against Sensirion's drawing.**
- **Part:** U5, `LSN_sensor_board.pretty/Sensirion_DFN-6-1EP_2.44x2.44mm_P0.8mm_SGP40`.
- **Evidence:**
  - The footprint has 0.55 x 0.4 mm pads at 0.8 mm pitch, rows 2.30 mm apart, and a 1.25 x 1.7 mm
    die pad with a 0.3 mm chamfer. That leaves 0.25 mm from the die pad to the signal pads.
  - The design notes cite Sensirion's Fig. 14 (p16) for these numbers, but I could not read it (PDF).
  - Adafruit's proven SGP40 footprint differs: rows 2.45 mm apart and a 1.05 x 1.5 mm die pad, which
    leaves 0.43 mm.
  - The pin assignment is confirmed by Adafruit's reference design: pin 4 to GND, die pad to GND,
    VDDH direct, VDD through 4.7 Ω and a capacitor (adafruit/Adafruit-SGP40-PCB).
- **Fix:** kc (or this reviewer, with permission) reads Fig. 14 of the SGP40 datasheet v1.2 and confirms
  the four numbers before ordering. The PDF is 936 KB, from
  https://sensirion.com/media/documents/296373BB/6203C5DF/Sensirion_Gas_Sensors_Datasheet_SGP40.pdf.

**M6. The cable route is not modelled. It looks feasible, but it is tight where it leaves the SHIM.**
- **Parts:** W1 (ghost) and B3. Steps 5, 7 and 8.
- **Evidence (from the STEP and STLs):**
  - The SHIM's connector faces the SD-card end wall (SparkFun's photos and board file; step 5 agrees).
  - The SHIM's end is at x = -25.4. A mated plug reaches about -29.5. The wall's inner face is at
    -34.1, and the lid skirt starts at about -32.4 from z 24 up.
  - So the cable turns within about 3 to 4.5 mm of the plug. It cannot drop past the Pi's end: there
    is 1.6 mm between the Pi edge (-32.5) and the wall.
  - It must run over the SD card and the mini-HDMI (top z 21), drop through the 7 mm gap at the Pi's
    port edge (y -13.5 to -20.5), and enter the floor slot.
  - The floor slot is 6.9 x 4.4 mm at x -23.45 to -16.55, y -19.45 to -15.05. It is centred over J1,
    and a JST SH plug passes through it.
  - My estimate of the path is about 60 to 65 mm, which leaves about 35 mm of slack to tuck under the
    Pi.
  - With a mini-HDMI cable plugged in, the Qwiic cable would sit in front of that port.
  - The assembly-instructions skill (rules 5 and 6) asks for each cable route to be sketched and the
    lid closed over it.
- **Fix:** add a first-unit line to the traveller: "lid snaps home with W1 routed over the SD end; cable
  not pressed by the lid skirt". Better, sketch W1 in the CAD.

### Low

**L1. HDC3020 thermal-pad paste is 100 %.**
- **Evidence:** U3 pad 9's paste opening is the full 1.2 x 1.9 mm. TI's example stencil (DEF0008A,
  §11) is 1.13 x 1.71 mm, labelled 85 % coverage. On a pad that is left floating, extra paste can float
  or tilt the 2.5 mm part.
- **Fix:** set a paste ratio of about -15 % on pad 9.

**L2. Reference designators are on the fab layer only.** Layout 17 asks for them on the silkscreen. They
help at bring-up and rework. Low because JLCPCB places from the CPL, which is the reason the design
notes give.

**L3. No power net class.** Only `Default` (0.2 mm) exists, and `.kicad_dru` has no `track_width`
rule for +3V3 or GND (Layout 3 and 10). The currents are small, so this is form, not risk.

**L4. Agent-router leftovers.**
- Tracks join J1's two MP pads (y 113.1) and J2's two MP pads, which are on no-connect nets. They are
  harmless floating copper.
- The audit's style flags (Tier 5) are already tracked as ECR6-7.

**L5. The SHT40 (ch1) and the HDC3020 (ch3) are both 0x44.** They cannot clash while the software opens
one channel at a time, as TP-002 step 1 does. Tying HDC3020 ADDR (pin 2) to VDD instead makes it 0x45
(TI Table 7-2), at no cost, and removes the clash if two channels are ever opened together.

**L6. No ESD protection at J2.** J2 is the spare port, reached from outside through the tray's end
opening, and its lines go straight to TCA9548A channel 2. If the spare port will be hot-plugged in use,
consider a 4-line TVS array at J2.

**L7. The ID memory is always writable.** M24C02 WC (pin 7) is tied to GND, by choice (design notes). If
the serial number should survive a software fault, pull WC up to VDD with a pad to short it during
programming.

**L8. Tray printability.**
- **J2 opening:** the end-wall opening is 7 x 7 mm. Its top edge is a 7 mm bridge, over design-for-x's
  5 mm, so expect a little sag.
- **M3 countersinks:** each countersink meets the 6.5 mm column's outer surface at z ≈ -11.5. That
  leaves a feather edge on the inner side, and the first layers there have almost no area. The screw
  head bears inside r = 3.0, so this is cosmetic.
- **Board-to-column gap:** the board edge (y ±14.5) is 0.3 mm from the three M3 columns (|y| from
  14.8). That is tight against JLCPCB's ±0.2 mm outline tolerance.

**L9. REQ-001's VOC pair.** REQ-001 asks for a VOC air-quality index from two makes. The BME688 gives
gas resistance; an index from it needs Bosch's BSEC library. TP-002 step 3 only asks for gas resistance.
Confirm with kc that this meets REQ-001, or reword it.

**L10. The design notes misstate the 3.3 V source.** They say the board's 3.3 V is "the controller's 3V3
rail, through the Qwiic SHIM" and that F1 protects that rail. In fact the SHIM makes its own 3.3 V with
an AP2112K (600 mA) from the Pi's 5 V, and header pin 1 is not connected (SparkFun Qwiic_Pi_SHIM.sch).
F1 protects that regulator. This is harmless, and both rails are 3.3 V, but the notes should say so.

## Checked and correct

### Sensor board, by part

- **TCA9548A U1:**
  - Pins 1 to 24 match SCPS207H Table 4-1. A0 to A2 are tied to GND, giving 0x70 (Table 7-1).
  - RESET has a 10 k pull-up to VCC (§7.4.1).
  - All 8 channels have 4.7 k pull-ups to +3V3. Upstream pull-ups are the Pi's 1.8 k; the SHIM has
    none (its schematic).
  - Vpass at 3.3 V is 1.9 V typ, below the bus voltage (§8.2.1).
  - Decoupling: 100 nF plus 1 µF.
  - Every channel is off at power-up (§7.4.2).
- **HDC3020 U3:**
  - Pins match SNAS778D Table 5-1: 1 SDA, 2 ADDR to GND, 3 ALERT left open (push-pull, "must be left
    floating"), 4 SCL, 5 VDD, 6 RESET to VDD (it has an internal 49 k pull-up), 7 ADDR1 to GND, 8 GND.
    The thermal pad is floating, which TI calls best practice (§8.4.1). Address 0x44.
  - 100 nF X7R (§8.3).
  - Land pattern matches DEF0008A: 0.6 x 0.25 mm pads at 0.5 mm pitch, rows 2.3 mm apart, 1.2 x 1.9 mm
    thermal pad, counter-clockwise from pin 1 top-left.
  - No pour and no vias within the 6 x 6 mm keep-out (§8.4.1: no copper below).
- **SHT40 U2:**
  - Pins 1 SDA, 2 SCL, 3 VDD, 4 VSS, using KiCad's SHT4x footprint, which has no centre pad. These
    match Adafruit's footprint.
  - 0x44 for -AD1B (Sensirion driver).
  - 100 nF; 5 x 5 mm keep-out.
- **LPS22HH U4:**
  - Pins match KiCad's library and Adafruit's. Pin 3 (reserved) to GND, as ST's staff on ST Community
    require.
  - CS high selects I2C. SA0 to GND gives 0x5C (ST lps22hh_reg.h: 8-bit 0xB9).
  - INT_DRDY is open.
  - 100 nF each on VDD and VDD_IO.
- **BME688 U6:**
  - Pins 1 GND, 2 CSB to VDDIO (I2C), 3 SDI, 4 SCK, 5 SDO to GND (0x76, Bosch BME68x API), 6 VDDIO,
    7 GND, 8 VDD.
  - Footprint is KiCad's Bosch LGA-8 clockwise, which is the BME680 default. Bosch's FAQ says the
    BME688 fits any BME680 board.
  - 100 nF each on VDD and VDDIO.
- **SGP40 U5:**
  - Pins 1 VDD (through 4.7 Ω with 1 µF), 2 VSS, 3 SDA, 4 GND, 5 VDDH (1 µF), 6 SCL, die pad GND. This
    matches Adafruit's reference.
  - 0x59 (Sensirion driver).
  - R19 C23164 is 4.7 Ω (JLCPCB, LCSC).
- **M24C02-W U7:**
  - E0 to E2 to GND gives 0x50. WC low enables writes. VCC 2.5 to 5.5 V covers 3.3 V.
  - 100 nF.
- **Power:**
  - F1 rating is adequate (see the requirement table).
  - D1 cathode is pad 1, to GND, with its anode through 1 k to +3V3: about 1.4 mA, polarity correct.

### Board as a whole

- All 16 LCSC numbers match their MPN, manufacturer, package and value, and all are in stock on
  2026-12-09.
- `bom.csv` quantities match the schematic: 8 x 100 nF, 3 x 1 µF, 16 x 4.7 k.
- The JLC BOM and the CPL list every placed part and leave out MP and TP.
- The KiCad-library footprints have pads identical to KiCad 10's library.
- The released Gerbers match the board (geometry), and the zip matches the folder.
- No stale zones.
- Copper keep-outs under U2 and U3. A thermal slot separates the T/RH half from the heated VOC sensors.

### Housing and build package

Measured on the rev A STLs, placed by the rev C assembly STEP: tray z -14 to 0, body 0 to 28, lid 24 to 30;
72 x 45 x 44 mm.

- **Insert holes against `heat-set-inserts.csv`:**
  - M2: 3.22 mm diameter, 5.0 mm deep in both the tray and the body bosses. The table asks for 3.2004 and
    at least 3.30; the insert is 2.5 mm long.
  - M3: 5.23 mm diameter, 9.5 mm deep in the body pillars. The table asks for 5.2324 and at least 5.715;
    the insert is 3.8 mm long.
  - Bosses: M2 about 5.6 to 6 mm, M3 pillars about 8.5 mm, both at least 1.5 times the insert diameter.
  - Holes are straight and blind, at least 1 mm deeper than the insert.
- **M3 x 20 flat head (HWB-0009):**
  - The head sits in a 90° countersink in a 6.5 mm counterbore, head top 2.5 mm above the tray's
    underside, so it is recessed.
  - It passes a 3.4 mm clearance hole, grips the full 3.8 mm insert, and its tip at z 8.5 stops 1.0 mm
    short of the hole bottom (9.5).
  - Drive is a 2 mm hex key.
- **M2 x 5 (HWB-0036):**
  - Through the 1.6 mm sensor board, it grips the full 2.5 mm insert; the tip at -11.4 has 1.6 mm to the
    hole bottom.
  - Pi: the tip is at about 12.6 against a hole bottom at 11.
  - The Phillips #0 shaft clears the walls and the SHIM, with 1.6 mm to the SHIM edge at the (-29, 13)
    hole.
- **J1 to the SHIM:** the floor slot is directly above J1 and passes the plug (M6 for the rest of the
  route).
- **J2:** a 7 x 7 mm opening in a 2 mm end wall, on J2's axis.
- **Keyholes:** two keyhole slots in the tray floor. A head in a keyhole has about 1.5 to 2 mm below the
  board.
- **BOM against the instruction:** H1 6 = 4 + 2, H2 6 = 4 + 2, H3 3, H4 3, A1 to A4, B1 to B4 and W1 all
  match, and the final check counts 9 screws.
- **Assembly order:** steps 1, 2, 4, 5, 6, 7, 9 and 10 can be done in the order given with the tools
  listed (see M2 and M3 for steps 3 and 8).
- **Fusion skill rule:** screws driven from the underside are flat-head.

## Against the designer's records (read after my list)

Already in `findings.csv`:
- ECR6-7 (agent router) covers Tier 5 and part of L4.
- ECR6-2 (HDC3020 pick-and-place nozzle) and ECR6-6 (LPS22HH 0.12 mm rule): I agree with both, and
  neither is in my list.
- ECR6-5 covers the J2 plug fit and the keyhole fit. I measured the J2 opening at 7 x 7 mm against the
  finding's 7 x 8; within my 0.5 mm grid.
- ECR6-10 (cable length) is consistent with M6's estimate. ECR6-10 and ECR6-11 cover the Pi bosses' fit
  and stiffness, not the tray bosses in M2.

New, not in the records:
- H1 (CPL rotations and preview);
- H2 (HASL against ENIG);
- M1 (Standard-only PCBA and the pre-order connector);
- M2 (tray bosses against the insert iron);
- M3 (turn-over and location at step 8);
- M4 (stale AN-001 and AN-002);
- M5 (SGP40 land pattern not confirmed independently: the design notes cite Fig. 14, but the numbers
  differ from Adafruit's);
- M6 (W1 route at the SHIM end and under the lid);
- L1, L3, L5 to L10.

The design notes' own claims that are wrong:
- "Economic PCBA" (M1);
- "EEPROM Preferred Extended" (M1);
- "the controller's 3V3 rail" (L10).

## What this review could not do

- **Maker PDFs:** I read no Sensirion, ST or Bosch PDF. kc can approve downloads of:
  - SGP40 datasheet, 936 KB, sensirion.com (M5);
  - LPS22HH datasheet and AN5227, st.com, size not shown;
  - BME688 datasheet BST-BME688-DS000, bosch-sensortec.com, size not shown;
  - BME680 handling and soldering instructions;
  - M24C02 DS9398.

  Then the pin tables and land patterns can be confirmed at the source.
- **JLCPCB preview:** it needs an upload, which was not allowed (H1).
- **kicad-happy DFM:** not installed.
- **The sensor board inside the assembly STEP:** it is the KiCad export. The SHT40, HDC3020 and SGP40
  have no 3D bodies in it, so sensor-to-housing clearance at those parts was taken from the board's
  heights, not from the STEP.
