# LSN-A-0002 Sensor board: design notes

ECR-006. Written by design-agent (Claude Code), 2026-12-08, from the conversation with kc and the
datasheets below. Not reviewed by a person yet.

The design is the KiCad project in this folder (`LSN-A-0002_sensor_board.kicad_pro`). The bare PCB
is LSN-0003 rev A, the assembled board LSN-A-0002 rev A.

## Routing of 2026-12-13 and 2026-12-14: placement rounds, power drawn by hand, Freerouting for the rest

kc, 2026-12-13: "Ok, we should be free routing and redoing this board and running an independent review
afterwards. No reason why you should be doing this yourself. We have it installed; please install it in this
environment if needed. Do this again. Go and ensure it's following the latest KiCad skills with updated JLCPCB
requirements." Then, asked whether the skill draws the sensitive nets before the autorouter: "Yes, do it the
skill's way", "but you can compare it with the best option so far". 2026-12-14, on the result: "Do it on s3."

This replaces the routing by the agent's own router (finding ECR6-7) and the BMP581 fan-out of the section below.
The skill followed is the KiCad skill on playbook PR #35 (`kicad-design/ai-routing-lessons`, not merged yet):
placement rounds, critical nets drawn deliberately and locked, the rest with Freerouting, clean-up, audit. Rules:
`LSN-A-0002_sensor_board.kicad_dru` (the private add-on's `jlcpcb-2layer.kicad_dru` plus the BMP581 rule), as before.
Tools and every attempt are in `routing/` (`LSN-A-0002_routing_attempts.csv` has one row per attempt).

**Net intent (set before routing):**

| Net | Carries | Width | How routed |
|---|---|---|---|
| +3V3_IN | 3.3 V from Pi pin 1 to the polyfuse F1 | 0.5 mm (class Power) | Drawn |
| +3V3 | 3.3 V after F1 to every part and J2 | 0.25 mm | Drawn |
| GND | return | pours on both layers over the block; 0.25 mm tracks on the tongue | Drawn on the tongue; pours on the block |
| SGP40_VDD | SGP40 VDD through R19 (4.7 ohm), C7 at U5 pin 1 (datasheet Fig. 5) | 0.25 mm | Drawn |
| I2C_SDA, I2C_SCL | 100 kHz bus | 0.25 mm | BMP581 and SHT40 exits drawn; the rest Freerouting |
| Net-(D1-A) | LED, about 1 mA | 0.25 mm | Freerouting |

+3V3 and GND stay 0.25 mm: 250 mA at most (F1 hold); IPC-2221 gives about 0.9 A for 0.25 mm of 1 oz outer copper
at 10 °C rise, and the sensors' 0.5 mm-pitch pads take nothing wider. The tongue has no ground pour (heat from
the Pi and the SGP40's heater, RISK-016; the SHT40 datasheet asks for no copper near the sensor).

**Placement rounds (r0 to r5), housing-fixed parts not moved** (J1, MP1, J2, D1, U2, U4, U5): each round routed
with Freerouting as a quick test and scored by the audit. r4 won (airwires 185 mm, 17 crossings, against 198 mm
and 19 as committed): C7 beside the SGP40's VDD pin (92.1, 107.3), R19 above it (92.6, 105.0, 180°), F1 1.1 mm
clear of J1's hand-soldered pins (109.65, 107.6), U7 0.6 mm lower (111.0, 111.6). r2 (F1 0.3 mm from J1 pin 3)
and r3, r5 (longer) were rejected. For the final routing C5, C6 and C8 are turned 180° so each capacitor's supply
and ground pads face the pins they serve (C5 270°, C6 180°, C8 270°); capacitors are not polarized.

**Freerouting alone (r6 to r11) did not work round the BMP581.** Its ten pads share one solder-mask opening, and
Freerouting ran bare +3V3 track across the middle, past ground pads (a solder-bridge risk); every keep-out that
prevented that left BMP581 pins unrouted. The best of those boards (r4 routed whole) has five such tracks.

**Final routing (s3), the skill's way:**
- `routing/draw_power.py` removes every track and draws +3V3_IN, +3V3, SGP40_VDD and the tongue's ground, and
  the BMP581's and SHT40's bus exits (that corner has one way out), all locked. Every BMP581 pad leaves outward;
  nothing crosses the inside of its mask opening. The tongue's ground runs on the bottom along the foot of the
  VOC section and up its slot side, leaving the side towards the neck free for the bus.
- `routing/freeroute.py` (Freerouting 2.6.0, Java 25, 2 GB) routes the rest round the locked tracks, with rule
  areas for the screw head round MP1, J1's two 5 V pins and no via under the serial box, and a router-only
  keep-out over the BMP581's opening.
- Clean-up by hand afterwards, each checked by DRC: Freerouting's 0.20 mm tracks widened to 0.25 mm where they fit
  (`widen.py`); its ground tracks lying under the bottom pour removed (the pour joins them); SDA's second path
  round U7 and under J2 to TP3 (a loop) replaced by one 9 mm bottom track from the neck run to J1's SDA run; one
  via moved 0.03 mm off J2 pin 4 and its track squared to 45°; a ground jog at C8 squared.

**Checks of the final board:** DRC 0 errors, 0 unconnected, parity clean (14 warnings: footprints differ from the
library copies, as before); ERC 0; routing audit no flags; no bare track next to another net's pad inside a
footprint's mask opening (`routing/mask_check.py`); connector check: J2 opens 1.5 mm from the board edge, no flags.

| | Committed (own router) | r4, all Freerouting | Final (s3) |
|---|---|---|---|
| Airwires, crossings | 198 mm, 19 | 185 mm, 17 | 183 mm, 14 |
| +3V3 routed / shortest | 1.41 | 1.65 | 1.33 |
| Bends per +3V3 connection | | 3.2 | 1.3 |
| Vias | 47 | 18 | 27 |
| Bare track by another net's pad in the BMP581 opening | 0 | 5 | 0 |
| Bottom-layer share of track | | 35 % | 39 % |

The vias above r4's are mostly ground: on the tongue every ground pad reaches the bottom ground track through its
own via (no pour there), and stitching vias join the two pours on the block. A via is not a gain in itself; at
JLCPCB they cost nothing and are tented.

**After the pre-fab audit (2026-12-14, `fab/LSN-A-0002_rev_A/LSN-A-0002_prefab_audit_rev_A.md`, a fresh agent
session):** the BMP581 pads set to Bosch's land pattern (0.325 x 0.3 mm, centres 0.7625 mm from the middle,
datasheet Fig. 32; they were 0.375 mm long), in the library footprint and on the board; the board's 0.12 mm rule
at U4 removed (nothing uses it); both ground pours kept 0.5 mm from the board edge (rule in the `.kicad_dru`), clear
of JLCPCB's break-off tabs. Checks again: DRC 0 errors, 0 unconnected, parity clean; ERC 0; audit no flags; mask
check 0 (its threshold raised to 0.03 mm² because a pad's straight exit now crosses 0.095 mm of bare copper before
the opening's edge, 0.024 mm²). The audit's orientation table for the JLCPCB preview is finding ECR6-53.

**Changed outputs:** Gerbers, drill files and the zip; the CPL (C5, C6, C7, C8, F1, R19, U7 moved or turned); the
DRC and ERC reports, the routing audit and the top render. Parts and the BOM are unchanged. The JLCPCB cart item
is replaced (2026-12-14: Y42, 142.98 USD for 5, kc's OK; Y22 removed; uploaded again the same day as Y43 under the
name LSN-A-0002_LSN-0003_sensor-board_rev_A, same files and price, Y42 removed), its preview checked against
`fab/LSN-A-0002_rev_A/LSN-A-0002_placement_check_rev_A.png` (U2, U5, U7, J2 right; U4 and D1 not readable in
JLCPCB's models, left to JLCPCB's placement confirmation, which now waits for our approval; `jlc_rotations.csv`).
Not changed yet: the Fusion board model (`LSN-A-0002 Sensor board`) still has C7, R19, F1 and U7 where the
committed board had them.

## Change of 2026-12-10 (evening): a small HAT over header pins 1 to 6, BMP581 for pressure

kc, on the JLCPCB quote of the upright board: "It's still I2C, right? BMP581. Yeah, get off the difficult flag,
that's better, and keep the others. I don't think the angled connector is needed. Just extend it a bit past the
Pi as a HAT and we're good; doesn't have to be too extreme. I see how much vents there are in the housing; it's
pretty much all open. Some mounting holes above the Pi (honestly like 1) may be enough for securing." Then, on
who fits the socket: "Yeah, leave J1 off; we can buy this."

- **Pressure sensor: Bosch BMP581 (U4, ECE-0015, JLCPCB C5362283)** in place of the LPS22HH, which JLCPCB
  flagged as hard to assemble. I2C at 0x46 (SDO to GND), CSB to 3.3 V selects I2C, INT to GND (not used),
  VDD and VDDIO from 3.3 V with C5 and C6. 30 to 125 kPa. Land pattern drawn from Bosch's datasheet
  (BST-BMP581-DS004): 10 pads 0.3 x 0.375 mm, one solder-mask opening round all of them, as Bosch draws it.
  The SHT40 and SGP40 stay.
- **The board is a HAT, flat above the Pi** on header pins 1 to 6: a straight 2 x 3 socket J1 (ECJ-0008,
  Samtec SSQ-103-01-T-D, Mouser; until 2026-12-11 the Sullins PPTC032LFBN-RC) on the bottom, pad n on header pin n (1 3.3 V, 3 SDA, 5 SCL, 6 GND; 2 and 4,
  the 5 V pins, not connected). One M2.5 hole MP1 over the Pi's pin-1 corner hole: a 12 mm nylon standoff
  HWS-0006 goes through the Pi into the base insert, and an M2.5 x 6 screw HWB-0003 holds the HAT on its top.
  Board top 1.8 mm below the lid lip.
- **BMP581 INT (U4 pin 7) to GND, checked against finding ECR6-45 (2026-12-10):** Bosch's datasheet
  BST-BMP581-DS004-13, section 6.2, recommends connecting an unused INT pin to GND rather than leaving it floating,
  with INT_CONFIG.int_en kept disabled; section 4.7.3 says the interrupt pin is disabled after power-up. So the board
  follows Bosch. The condition moves to the software: nothing may enable INT (bringup.py does not write INT_CONFIG;
  a library that enables it at start, such as Adafruit's BMP5xx as the reviewer reports, must not be used as is).
- **Socket height against the standoff (2026-12-10; kc: "Check the height of the socket and ensure it matches the
  standoff length."):** Sullins drawing 10492 rev L (`_P_C_ _ _LFBN-RC`): body .335 in [8.50 mm], tail .126 in
  [3.20 mm], insertion depth .236 in [6.00 mm] (ref). The Pi's header base is 2.5 mm and its pins 8.5 mm above the Pi
  (supplier model), so a socket seated on the base puts the board at 11.0 mm. McMaster's M2.5 standoffs come in 10
  and 12 mm, not 11, so the 12 mm HWS-0006 stays and the socket is soldered flush to the board's underside on the
  bench (step 4), not on the Pi: it then stops about 1 mm above the header's base with the pins 5.0 mm into its
  6.0 mm, and the 1 mm takes up the socket's and header's tolerances, so the socket never fights the standoff.
  Soldered on the Pi with the socket pushed down onto the base, its tails would show only about 0.6 mm above the
  board (finding ECR6-44).
  **Socket changed to Samtec SSQ-103-01-T-D (2026-12-11; kc: "Makes sense, add the Samtec one," so it can come
  from Mouser):** Samtec drawing SSQ-1XX rev BH and the SSQ through-hole catalog page: body .335 in [8.51 mm],
  lead style -01 tail .104 in [2.64 mm], insertion depth .145 to .250 in [3.68 to 6.35 mm], -55 to 105 °C with tin.
  The body is 0.01 mm taller than the Sullins part, so the stack above holds: with the socket flush under the board,
  the pins go 5.0 mm in (inside 3.68 to 6.35) and the tails stand about 1.1 mm above the board top, below the lid
  lip at 1.8 mm. The -03 tail (10.00 mm) would hit the lid. Soldering on the Pi is now ruled out outright: seated on
  the header's base, the shorter tail would not come through the board.
- **J1 is not fitted by JLCPCB.** The builder buys it and solders it (kc, above): every JLCPCB part is on the
  top side, so the order is single-sided Standard PCBA with no hand-soldering fee. `jlc.py` leaves out every
  line whose supplier is not JLCPCB and names it ("fitted by hand"). J1's pads join the ground pour through
  thermal spokes so a hand iron can heat them. This is soldering by the builder, against REQ-008 as written
  (finding ECR6-35).
- **Outline, 37 x 21 mm:** a block 18 x 21 mm over the Pi's pin-1 end (J1, F1, the ID memory U7, the power light
  D1 and R1, the test points, the spare Qwiic port J2 opening to the lid); a neck 3.5 x 8 mm through the
  divider wall; the sensor tongue 15.5 x 16 mm past the Pi's SD-card end, with the SGP40 at the neck end and the
  BMP581 and SHT40 at the tip behind the 1.6 mm slot. Ground pour on the block only, as before.
- **The tongue lies over the Pi's SD-card end, so the card cannot be reached from outside** (kc, 2026-12-10,
  asked which way the tongue goes: "Past SD end, lose SD access"). The card is changed with the lid and the HAT
  off, with tweezers through the opening in the divider (finding ECR6-38).
- **BMP581 fan-out drawn by hand in the router script:** its SDA pad sits between two GND pads, and the router
  alone closed rings round it. The script draws fixed stubs first (VDD and VDDIO joined at the top right, GND
  7, 8, 9 joined on the right, GND 3 and 5 joined round SDA's via on the left, SCL up, CSB down to a via), then
  routes from their ends: 0 failures, DRC 0 errors, 0 unconnected, parity clean; ERC 0.
- **Housing (LSN-A-0001 rev C):** base LSN-0001 rev B v10 (numbered LSN-0007 until 2026-12-10, DEV-004; walls 26 mm, inside 16 mm on the header side, pod
  17.5 x 19.5 mm past the SD-card end, divider wall with a notch for the neck, Pi inserts at the two diagonal
  corners: the standoff at the pin-1 corner, a screw opposite; no board ribs, no light window); lid LSN-0002 rev B v9 (was LSN-0009)
  (six lip runs, snap bumps, an opening for a cable into J2, a hole over D1).
- **JLCPCB quote (2026-12-10):** 142.61 USD for 5 assembled (was 201.43 USD for the upright board), before
  shipping and duties: Standard PCBA (JLCPCB lists the BMP581 as Standard only), one side, X-ray added for the
  BMP581. In the preview the BMP581 needs no rotation correction (`jlc_rotations.csv`); its model also shows a
  '1' at another corner, so the order sets "Confirm Parts Placement" (finding ECR6-40).
- **JLCPCB rules of 2026-12-10 (kc changed the private KiCad add-on's rule file; "Had to change DRC rules for
  JLCPCB; please look that over and review the PCB routing again."):** the board's rule file is now the add-on's
  `jlcpcb-2layer.kicad_dru` as merged on 2026-12-10 (every via at least 0.20 mm from every pad of any net, so the
  tented mask between them holds; pad to pad 0.15 mm), followed by this board's BMP581 rule, now for tracks only
  (finding ECR6-52). Against it the routed board had 32 errors, all vias near pads of their own net, because the
  router kept vias clear of other nets only (finding ECR6-51). The router now keeps every via 0.20 mm from every
  pad; the board was re-routed from the same placement, then tidied (22 track pieces lying inside longer ones
  removed). DRC 0 errors, 0 unconnected, parity clean; 47 vias, all 0.6/0.3 mm; silk text all at least 1.0 mm high
  and 0.15 mm stroke; the mask gerbers have no via openings, so the vias are tented as ordered ("Tented" in the
  make-files README). J1's 5 V pads keep their 0.5 mm to the pour. Routing audit: 198 segments; the three acute
  corners it lists are inside pads (two tracks leaving one pad), and C7 stays 4.3 mm from the SGP40 (placement).
  Placement, parts, the BOM and the CPL are unchanged, so the quote stands; the new Gerbers are not uploaded yet.
- **Considered and not taken:** the upright board on a right-angle socket (section below), kept as the record.

## Change of 2026-12-11: a serial number on every board

kc: "Yes, we want barcoding and traceability if it's not too expensive." JLCPCB prints a serial number on
each board for free (option "2D barcode (Serial Number)", JLCPCB help "How to mark on PCB", updated
2026-05-21; its order-number marking stopped in May 2026). A 5 x 5 mm QR code fits in one place only, with
no room for its number under it, so the board takes the number only, which a person can read and copy onto
the traveller.
- **Box:** a filled 10 x 2 mm rectangle on the bottom silkscreen at x 104 to 114 mm, y 115.7 to 117.7 mm,
  centred under `LSN-0003 rev A`, over the bottom ground pour, at least 0.5 mm from every pad, hole and via.
  JLCPCB prints the number inside it ("Specify Position").
- **Order setting:** Mark on PCB, 2D barcode (Serial Number): Number only, no prefix (the part number is
  printed beside it), unique number kept (a random string per order, so a number names its order),
  incrementing number from 0001, Specify Position. Numbers within an order may skip where boards are
  scrapped.
- **Where the number goes:** the traveller (sensor board serial and JLCPCB order), and the ID memory (TP-002
  step 2). So a board leads to its order by the number on its back or by its ID memory.
- **Files:** Gerbers re-exported with `kicad-cli pcb export gerbers --no-x2 --subtract-soldermask` and
  `kicad-cli pcb export drill --format excellon --excellon-separate-th --generate-map --map-format gerberx2`
  (the settings of the 2026-12-10 set); against that set only the bottom silkscreen changed, by the box.
  DRC 0 unconnected, the 14 footprint-library warnings as before. BOM and CPL unchanged.

## Change of 2026-12-10: an upright board on the Raspberry Pi Zero 2 W's header

kc, after the compact board: "Can we revisit putting a Pi Zero 2 W, or anything that has a Linux OS capability
with Wi-Fi, on the same chip as the sensor? I would prefer this." The Raspberry Pi CM0 (the Zero 2 W's chip as a
module) was looked at and not taken: sold only in China, AliExpress from 33 USD, more than a Pi Zero 2 W, and
hand-soldered. kc then: "So, back to my initial thought: why not just a HAT, but take consideration of heating a
bit." The enclosure stays required (REQ-007): "Not hard to keep it required; just a thought."

The agent first laid out a full HAT (a 2 x 20 socket over the whole header, standoffs at the Pi's camera end, a
tongue past that end; routed, 85 x 30 mm). kc, on that layout: "Can we go on the other side? The pins only need to
be on the top 6 or so pins, kind of like the Qwiic SHIM. We can use the other mounting holes on the opposite side.
Sorry, I should really give you more context first. Otherwise it looks fine." Then: "Is there not like a 90 degree
connector I can use?" and, on the agent's description of an upright board: "Yeah, redo it with this."

- **The board stands upright on header pins 1 to 6.** A right-angle 2 x 3 socket J1 (ECJ-0016, Hong Cheng
  HC-PM254-8.5H-2x3PW-02A, 8.5 mm long, through-hole, fitted by JLCPCB on the bottom side) plugs onto pins 1 to 6
  of the Pi Zero 2 W's pre-soldered header (ECM-0004). The board's bottom edge is the socket's mating face, resting
  on the header's plastic base; the bottom side faces the Pi and the board lies along the Pi's header edge,
  overhanging it by about 0.6 mm. No standoffs, screws or mounting holes: the socket and the housing hold it.
- **Socket pads:** J1 pad n sits on header pin n: pad 1 on pin 1 (3.3 V), pad 3 on pin 3 (SDA, GPIO2), pad 5 on
  pin 5 (SCL, GPIO3), pad 6 on pin 6 (GND); pads 2 and 4 sit on the 5 V pins 2 and 4 and are not connected.
- **Mirror correction (2026-12-10):** the first upright layout was drawn mirrored. Fitted in the CAD with its
  socket on pins 1 to 6, its tongue lay over the Pi instead of past the SD-card end, and the pads were wired for
  the reversed order above (pad 5 on pin 1). The agent mirrored the layout (outline, every part, rotations) so
  the tongue runs past the SD-card end with the top side facing away from the Pi, rewired J1 pad n to pin n, and
  routed again: DRC 0 errors, 0 unconnected; ERC 0. Caught before anything was ordered (finding ECR6-32).
- **Socket body sizes unconfirmed:** JLCPCB gives no drawing for this socket. The layout uses KiCad's generic
  8.51 mm right-angle socket (rows 1.27 and 3.81 mm from the board). Check against the part, or JLCPCB's 3D
  preview, before the housing is fixed. Alternate: CJT A2541HWR-2x3P (C5333425), which has a datasheet.
- **JLCPCB preview and quote (2026-12-10, kc: "Yes, upload it."):** every part on its mark; J1 needed a quarter
  turn and its CPL point moved to the centre of its pins (`jlc_rotations.csv`, offset columns read by `jlc.py`).
  201.43 USD for 5 assembled, before shipping and duties (finding ECR6-22): both sides assembled, J1 by hand.
- **Power and bus:** 3.3 V through F1; the board's pull-ups R3 and R4 are taken off (the Pi has 1.8 kohm on GPIO2
  and GPIO3). The Qwiic input, the Qwiic SHIM, the Qwiic cable and the plate are gone. Spare port J2 stays, its
  opening at the board's top edge. The M24C02 stays on the main bus as the board ID memory.
- **Outline (heat):** a block 21 x 20 mm over the Pi's pin-1 end; a neck 5 mm long and 8 mm tall where the
  housing wall is; the sensor tongue, 18 x 16 mm, past the Pi's SD-card end (shortened on 2026-12-10, kc: "No reason
  it needs to extend that far out. Shorten it."). The SGP40 (heated, about 9 mW) is
  at the neck end of the tongue; the LPS22HH and the SHT40 are at the tip, behind a slot 1.6 mm wide cut up from
  the tongue's bottom edge to 4.5 mm from its top, with the SHT40 low on the tip, below the rising warm air. No
  copper pour on the neck or tongue: four tracks (3.3 V, GND, SDA, SCL) cross the neck; the ground pour stops at
  the block. The board is upright, so air passes both faces. 44 x 20 mm overall (was 50 x 20).
- **Housing (LSN-A-0001 rev C, kc 2026-12-10: "Yes, build it."):** a vented base LSN-0007 with the Pi on four
  bosses, held by two M2.5 pan-head screws into inserts in two diagonal bosses and a sensor pod past the SD-card end; a divider between them with a
  slot for the board's neck, ribs at the pod end for the tongue tip, and two ribs under the lid LSN-0009 either side
  of the board's top edge. The lid snaps on (kc, 2026-12-10: "Let's make the lid a snap fit like previously; screws
  are a waste. Even two screws are good enough to secure the Pi."): a lip inside the walls with four half-round
  bumps into grooves in the base, as the rev B lid; an opening over J2; a small
  window in the back wall shows D1. The divider slot, the tip ribs and the lid ribs leave 0.55 mm each side of the
  board, with 0.5 mm lead-in chamfers, and the lid is 0.96 mm above its top edge, so a board that leans about 1.5
  degrees on its socket still fits (kc, 2026-12-10: "Yes, open them up"). 94.5 x 39.6 x 33.6 mm. No new CFD (kc, 2026-12-09); TP-002 measures, with the
  SGP40 heater on and off.
- **Considered and not taken:** the full HAT above (2 x 20 socket, standoffs), the compact 35 x 20 mm board on a
  plate above the Pi (sections below) and the CM0.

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
- **Outline, holes, J1, J2 and D1 did not move at first,** so the housing (tray, body, lid) was unchanged
  then. That was overtaken the same day (next section).
- **Software:** the rev B program (lsn-node) reads a BME280 at 0x77; it needs the SHT40 and LPS22HH
  drivers for rev C. `bringup.py` already reads them (TP-002).

## Change of 2026-12-09 (afternoon): compact board, stacked housing

kc asked for a smaller board and a simpler housing: "No, I want it smaller. This isn't always needed to be
paired with a Pi Zero; that is our choice. Realistically it just needs the connector for the I2C to some other
device. Any CFD study is probably going to be similar. This board, especially with less sensors, should be a
piece of cake to redo. Anyway, please redo it with a compact size. I still want a simpler housing. How about
using standoffs to secure the Pi, then have a plate to separate the Pi and the custom PCB, then screw in the
PCB to the plate? That would be cleaner than two bays, and well ventilated for both sides. I don't like the
complex design as it currently is." kc's choices, the same day: sensor board on top, the Pi below the plate;
"I want walls but well ventilated"; about 35 x 20 mm; M2.5 nylon standoffs.

- **Board:** 35 x 20 mm, two M2.5 holes at opposite corners (29 x 14 mm apart), laid out and routed again by
  the agent's router (same rules as before). The circuit is unchanged.
- **J1 at the short edge.** kc, on the first compact layout: "The connector between the SHIM and the board
  should be oriented near the cutout? Is it just a 180 degree rotation here? And just have a notch, no need for
  a square cutout." A half turn would not do it: it only moves J1 between the long edges, and the connector at
  the short edge was J2, which is after the polyfuse, so feeding the board through it would bypass the fuse. J1
  and J2 swapped places instead: J1 (in, through F1) at the short edge, facing the plate's cable notch; J2
  (spare) at the long edge. Routed again, 0 failures.
- **Housing (LSN-A-0001 rev C):** a vented base LSN-0007 with the Pi on four 12 mm nylon standoffs HWS-0006
  (male end through the Pi's holes into M2.5 inserts in the base bosses), a solid plate LSN-0008 screwed to the
  standoff tops with four countersunk M2.5 screws, and the sensor board on two bosses on the plate. Open at the
  top; vent slots 2 mm at 5 mm pitch in every wall, below the plate (Pi) and above it (sensor board). Unit
  71 x 36 x 31 mm. The tray, body and lid drafts (LSN-0004 to LSN-0006, never released) are retired; their
  part numbers are not reused.
- **Heat:** the Pi is now under the sensors, with the solid plate between them. The CFD of the two-bay housing
  was not run again for this layout (kc: "Any CFD study is probably going to be similar"); finding ECR6-24.

## Board requirements (KiCad skill, section 1)

| Item | Value |
|---|---|
| Does | Carries one sensor for each reading (REQ-001: temperature and humidity, pressure, VOC), a board ID memory and a spare Qwiic port, all on one I2C bus |
| Supply | 3.3 V from the Pi's header pin 1, through a 250 mA polyfuse F1. Draw about 6 mA |
| Interfaces | J1 straight 2 x 3 socket on the bottom onto Pi header pins 1 to 6 (3.3 V, SDA, SCL, GND); J2 spare Qwiic port on the same bus, opening up through the lid |
| Size | 37 x 21 mm HAT, 2 layers, 1.6 mm; one Ø2.7 mm hole for M2.5 over the Pi's pin-1 corner hole, on a 12 mm standoff (2026-12-10, evening) |
| Fabricator | JLCPCB, Standard PCBA (for the SGP40 and BMP581 land patterns; JLCPCB adds rails and fiducials), ENIG for the fine-pitch and no-lead parts, every JLCPCB part on the top side; J1 bought separately and soldered by the builder (kc, 2026-12-10) |
| Approach | Rung 2: each sensor from the manufacturer's application circuit |
| Builder | Solders J1 (six joints), then plugs the board onto the header and fits one screw (kc, 2026-12-10; against REQ-008 as written, finding ECR6-35) |

## Addresses

One bus, no two devices on one address (AN-002):

| Part | Measures | Address |
|---|---|---|
| Sensirion SHT40-AD1B (U2) | temperature, humidity | 0x44 |
| ST M24C02 (U7) | board ID memory | 0x50 |
| Sensirion SGP40 (U5) | VOC | 0x59 |
| Bosch BMP581 (U4) | pressure | 0x46 |
| spare Qwiic port J2 | (a sensor added later) | must keep clear of these four |

## Datasheets read (2026-12-08; the HDC3020, BME688 and TCA9548A rows are kept as the record of the first draft)

| Part | Datasheet | What it sets |
|---|---|---|
| Sensirion SGP40 | v1.2, Feb 2022 | Pins (Table 6, p7): 1 VDD, 2 VSS, 3 SDA, 4 to GND (no function), 5 VDDH, 6 SCL; die pad GND, soldered. VDD and VDDH from one supply; VDD through 4.7 ohm with 1 uF, VDDH 1 uF (Fig. 5, p8). Address 0x59 fixed. Land pattern Fig. 14, p16: pads 0.55 x 0.4, pitch 0.8, rows 2.3 apart (centre to centre), centre pad 1.25 x 1.7, chamfer 0.3 at pin 1 |
| Sensirion SHT4x | v7.3, Jun 2026 | 100 nF on VDD; SHT4x-AD1B address 0x44 fixed; no copper under the sensor except the pads (Fig. 17, p16) |
| TI HDC3020 | SNAS778D, Jul 2024 | Pins (Table 5-1, p4): 1 SDA, 2 ADDR, 3 ALERT, 4 SCL, 5 VDD, 6 RESET, 7 ADDR1, 8 GND, 9 thermal pad. ADDR, ADDR1 to GND = 0x44 (Table 7-2); ALERT left open; RESET tied to VDD; thermal pad soldered to a floating pad (p4, p36). 0.1 uF X7R on VDD (p34). No copper under it, heat sources away (p34 to 36). Land pattern DEF0008A (p42): pads 0.6 x 0.25, pitch 0.5, rows 2.3 apart, thermal pad 1.2 x 1.9. Pick-and-place nozzle 0.915 to 1.875 mm inside diameter (p41, note 4) |
| Bosch BME688 | BST-BME688-DS000-03 Rev 1.3 | Pins (Table 26, p51) as BME680; CSB to VDDIO selects I2C; SDO to GND = 0x76 (SDO must not float); 100 nF on VDD and VDDIO |
| Bosch BMP581 | BST-BMP581-DS004 | CSB to VDDIO selects I2C (it must not float); SDO to GND = 0x46; INT not used, to GND; 100 nF on VDD and VDDIO; land pattern and solder-mask opening from the datasheet's footprint drawing (added 2026-12-10, replaces the LPS22HH) |
| ST LPS22HH (first drafts) | DocID030890 Rev 2, Feb 2019 | Pin 3 reserved, to GND; pins 8, 9 GND; CS to Vdd_IO; SA0 to GND = 0x5C; INT_DRDY left unconnected (pulling it high selects I3C only, section 7.5, p35); 100 nF per supply pin |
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
- **Heat (RISK-016):** the heated VOC sensor (SGP40) is at one end of the board and the
  temperature, humidity and pressure sensors at the other, about 21 mm apart on the compact board (38 mm
  on the 66 x 29 mm board), with a 1.6 mm slot cut through the board between them from one long edge to
  the middle, leaving a bridge for the tracks. No copper
  pour within 2.5 mm of the SHT40 (its datasheet).
- **ID memory:** the bring-up tool writes one line of text, `LSN-A-0002 rev A <board serial> <order>`:
  the part number and revision, the JLCPCB serial printed on the board's back, and the JLCPCB order number
  (TP-002 step 2; 2026-12-11). WC is tied low, so writes are always enabled (simplest; the data can be
  rewritten by the same tool).

## Layout and checks (2026-12-09, compact board)

- **Placement** by hand, block by block: J1 at the left short edge, the temperature, humidity and pressure
  sensors with their capacitors and the bus pull-ups at the left, the ID memory in the middle, the VOC sensor
  at the right of the slot, the light, fuse and spare port J2 along the bottom edge, the four test points at
  the right. Positions are in `mkpcb_c.py`'s placement table (scratch tool, kept with the session notes).
- **Routing** by the router script the agent wrote (power and ground first, then the bus, with rip-up and
  reroute): 0 failures in 136 s. The KiCad skill asks for Freerouting; it is not installed here (no Java),
  so this routing is open as finding ECR6-7. Fine-pitch parts (LPS22HH) use 0.25 mm tracks into their pads;
  the rule file allows 0.12 mm clearance inside U4's courtyard only (ECR6-6). The SHT40's keep-out under its
  body is kept.
- **Silkscreen:** labels only (3V3, GND, SDA, SCL at the test points; IN and SPARE at the connectors; PN,
  revision and name on the back, all 1.0 mm high, JLCPCB's minimum); reference designators are on the
  fabrication layer, since JLCPCB places from the CPL file. Moving outlines to the fabrication layer makes DRC
  list 16 "footprint does not match the library" warnings; they are expected and are the only DRC items.
- **KiCad's checks (2026-12-09):** DRC 0 errors, 0 unconnected, schematic parity clean; ERC 0 errors, 0
  warnings. Routing audit: `fab/LSN-A-0002_rev_A/LSN-A-0002_route_audit_rev_A.txt` (143 segments, 50 vias;
  style flags only: 0.25 mm power stubs into the small pads, six tracks that double back).
- **Connectors (KiCad skill, Layout 4):** `pcb_connector_check.py`: J1's plug enters from the short edge
  (180°) and J2's from the long edge (90°), each 1.5 mm from the edge, no part in the plug's path; no flags.
  The cable W1 (Adafruit 4210) is wired pin 1 to pin 1, and J1 has the SHIM's pin order (1 GND, 2 3.3 V, 3 SDA,
  4 SCL; SparkFun Qwiic_Pi_SHIM.sch), so a straight cable is right on every pin (checked by hand: the SHIM is
  SparkFun's board, not in KiCad).
- **JLCPCB rotations:** U7 still needs its -90° model correction (CPL 270, `jlc_rotations.csv`); the other
  parts need none. The 2026-12-09 preview and quote were for the first draft; the compact board was never quoted
  (the upright board's quote of 2026-12-10 is in the section above).
- **Independent pre-fab audit (2026-12-09):** `02_design/reviews/ECR-006_independent_review.md`, findings
  ECR6-12 to ECR6-20, was of the first draft (two sensors per reading). The compact board has not had a review
  of its own (finding ECR6-23).
- **3D model:** `kicad-cli pcb export step --subst-models --user-origin 100x100mm` (origin at the board
  centre); Fusion design LSN-A-0002 Sensor board v7. Parts without a KiCad 3D model (the SHT40 and SGP40
  packages) are missing or approximate in it (unconfirmed); the outline and the mounting holes are the board's.
