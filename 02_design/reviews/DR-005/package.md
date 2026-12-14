---
id: DR-005
gate: change             # change-only review: ECR-006, agent-driven, one approval before anything is ordered
ecrs: [ECR-006]
prepared_by: design-agent
prepared_on: 2026-12-12
---

# DR-005 review package: ECR-006, rev C approved for build

Drafted in one pass from the ECR-006 design conversation (2026-12-08 to 2026-12-11), for one review.
Involvement: agent-driven. After the first release a change is a change request; an agent-driven one
needs its ECR line and one approval (SOP-004-A06), given here, on pull request #45, before anything is
ordered. This approval does for rev C what G2 did for rev A.

Review copy (Claude Docs, commentable): https://claude.ai/artifact/EX7EPNam9qDzhS3cEcFGWH. It holds the
decision, every open item with its proposed action, and one tab per document to review (assembly
instructions, TP-002, BOM, traveller, user guide). This file is the record.

## What this approval does

LSN-A-0001 rev C is **approved for build**, not released. The parts for 5 units (build B002) may be
ordered, including the sensor boards in the JLCPCB cart, and the units printed, built and tested.
Fixes found while building go in by pull request and keep the revision letter; each traveller records
the git commit and CAD version it was built from. Rev C is released (tagged) once the B002 units pass
TP-002 and the first-unit checks, with one line, as for rev B.

The rev B units built in B001 (LSN-A-0001-261202A and -261202B) are not changed and stay rev B.

**Approval question:** *Do you approve ECR-006 for build: LSN-A-0001 rev C, with LSN-0001 and
LSN-0002 rev B (deviation DEV-004) and LSN-A-0002 rev A, as in pull request #45 and this package, with
decisions 1 to 5 below as recommended, so that the parts for 5 units (build B002) can be ordered?*
(yes / no)

## How to review this (about 15 minutes)

1. Open the review copy. Read the five decisions: every one of the 39 open items in the tracker
   (31 findings, 7 risks, one deviation) is a row under one of them or under the paperwork that
   closes with the approval, with its proposed action. To change one, comment on its row or pick
   another value in its Proposed column.
2. Read the document tabs (assembly instructions with their pictures, TP-002, BOM, traveller, user
   guide) and comment anywhere you want a change before approving. Each comment is answered in its
   thread and the change made in the repository.
3. When nothing is left to change, answer on pull request #45 or in chat: "Approve DR-005 as
   recommended", or "Approve, except decision N: ...".

## Your decisions

1. **Housing: the new base and lid are rev B of LSN-0001 and LSN-0002, not new part numbers
   (deviation DEV-004).** They do not fit rev A units, so SOP-002 asks for new numbers; you chose to
   keep the numbers ("It really should just be a rev of the first sensor pod").
   **Recommend: approve DEV-004.** Reason: a printed housing is always replaced with its unit, never
   on its own, so nobody can fit the wrong one. Look at: steps 1 and 6 of the
   [assembly instructions](/03_build_package/LSN-A-0001_assembly_instructions_rev_C.pdf).
2. **The sensor board as re-routed on 2026-12-14.** Power and ground drawn by hand and locked, the rest
   routed by Freerouting, as the KiCad skill asks (ECR6-7 done); the BMP581's pads now match Bosch's land
   pattern and its fine-pitch exception is gone (ECR6-6, ECR6-52); every via 0.20 mm from every pad
   (ECR6-51). A fresh-agent pre-fab audit of this board found one high item, the part orientation check
   at the order (ECR6-53, in decision 5), and lows: board washing (ECR6-54, done); the rest
   left for the board's next revision (ECR6-20). Height: the Samtec socket soldered flush on the bench,
   on the 12 mm standoff (ECR6-37, ECR6-44; Samtec's drawing gives about 11 mm seated).
   **Recommend: accept for these 5 boards.** Reason: DRC and ERC clean, the routing audit raises no
   flags, and the independent audit passed every tier but the orientation check, which is done at the
   order; a fault costs one batch, about 143 USD, and shows up in the bring-up test (TP-002 step 1).
   Look at: the [pre-fab audit](/02_design/sensor_board/fab/LSN-A-0002_rev_A/LSN-A-0002_prefab_audit_rev_A.md),
   the board's [top render](/02_design/sensor_board/fab/LSN-A-0002_rev_A/LSN-A-0002_top_rev_A.png) and
   steps 4 and 5 of the [assembly instructions](/03_build_package/LSN-A-0001_assembly_instructions_rev_C.pdf).
3. **Heat and air at the sensors are not modelled for this layout; they are measured on the first
   units.** The board sits 12 mm over the Pi, and the VOC sensor's heater is on the same board
   (ECR6-24, ECR6-36, ECR6-50; RISK-001, RISK-013, RISK-016).
   **Recommend: accept; TP-002 steps 4 to 6 measure the offset and the airflow on every B002 unit,
   and a vent over the sensors goes in at the next lid change if they read poorly.** Reason: the node
   gives relative values (ECR-004), and you said "Any CFD study is probably going to be similar".
4. **No redundancy: one I2C bus and one sensor per reading, as rev B** (RISK-015, RISK-017).
   **Recommend: accept both.** Reason: the scope is "no change in requirements"; a failed board is
   swapped whole for about 41 CAD.
5. **Checks that happen later, not now.** You approve that they are scheduled; nothing is done or
   decided today.
   - At the order: every polarized part checked in JLCPCB's placement preview against the audit's
     table (`LSN-A-0002_placement_check_rev_A.png`; U2, U5, U7 and J2 already match in the preview of
     2026-12-14), and JLCPCB's own placement approved by us before production, U4 and D1 above all
     (auto-confirm is off; ECR6-22, ECR6-40, ECR6-53); stock checked on the day (ECR6-14, RISK-004).
   - On the first unit: the socket joints metered before power-up (RISK-005); the bring-up tool run
     on the new board (ECR6-4, ECR6-43); the snap-on lid tried (ECR6-34).
   - Before rev C is released: the socket ECJ-0008 put into the CAD assembly as its own part (ECR6-41),
     and the Fusion board model brought to the re-routed placement (C7, R19, F1 and U7 moved by up to
     1.1 mm; the assembly STEP and pictures still show the earlier places; nothing the builder does changes).
   - After B002: the product software `lsn-node` taught to read the new board (ECR6-3).
   **Recommend: yes.**

**Paperwork, no decision:** these close with the approval because the design they described is gone
or the work is done. Superseded by the board-on-the-Pi design: ECR6-5, ECR6-9, ECR6-11, ECR6-19, ECR6-23,
ECR6-25, ECR6-27, ECR6-30, ECR6-32, ECR6-33, ECR6-39 and the improvements FI-001 and FI-007. Done: ECR6-7 (routed with Freerouting, power drawn), ECR6-51 (vias 0.20 mm from every pad), ECR6-6 and ECR6-52 (exception removed), ECR6-29 (sensor slot), ECR6-54 (board cleaning off at JLCPCB; step 4 now says no-clean flux and no washing), ECR6-42 (socket
temperature rating read from Samtec: -55 to 105 °C).

**After you approve:** about 20 items stay open, none waiting on you: the scheduled checks in
decision 5, the five risks that the B002 tests verify (RISK-001, 004, 005, 013, 016), ECR-006 itself,
and the items already set for the next build.

---

# Reference

## Scope

| Item | From rev | To rev | Source |
|---|---|---|---|
| LSN-A-0001 Lab Sensor Node | B | C | Fusion LSN-A-0001 v55 (rev B stays v34; v55 only shows the base and lid orange) |
| LSN-0001 Base | A | B (not interchangeable, DEV-004) | Fusion LSN-0001 Base v10 (rev A stays v8 with its milestones) |
| LSN-0002 Lid | A | B (not interchangeable, DEV-004) | Fusion LSN-0002 Lid v9 (rev A stays v7 with its milestones) |
| LSN-A-0002 Sensor board (assembled; new) | - | A | KiCad `02_design/sensor_board/`; Fusion LSN-A-0002 Sensor board v12 (the board's STEP) |
| LSN-0003 Sensor board PCB (bare; new, never bought alone) | - | A | KiCad, same project; Gerbers `LSN-0003_gerbers_rev_A.zip` |
| TP-002 hardware bring-up, AN-001 heat, AN-002 power | B | C (draft) | `02_design/test_procedures/` |
| Build package LSN-A-0001 and its appendices A01 to A04 and A06 | B | C (draft) | `03_build_package/` |
| Operating and service guide | B | C (draft) | `04_user_documents/` |

## What changed

### 1. Why: cost and size for building in numbers
- **What and why:** rev B costs about 143.71 CAD a unit and is about 95 x 72 x 26 mm. kc, 2026-12-08:
  "Cost and sizing is what we care about for scaling number of units." On 2026-12-09 the scope was
  narrowed before anything was ordered: "Do the same thing but more optimized, no change in
  requirements." So the readings are the same as rev B (one sensor each for temperature and humidity,
  pressure and VOC), on a small board of our own instead of three Qwiic boards and cables.
- **Result:** about 103 CAD a unit before printing (table below), 90.5 x 36 x 28.5 mm in the CAD.
- **Who:** agent, directed by kc throughout (each layout choice is kc's, quoted in the worklog and
  `02_design/sensor_board/design_notes.md`).

| Part | CAD per unit |
|---|---|
| Sensor board LSN-A-0002, made and assembled by JLCPCB | 41.10 (28.60 USD: cart quote of 2026-12-14, 142.98 USD for 5) |
| Raspberry Pi Zero 2 W with header | 25.95 |
| Memory card (cheapest listed source) | 19.99 |
| Wall supply | 9.95 |
| Standoff, 2 inserts, 1 screw, socket J1 | 6.06 |
| **Total, before printing, tax, shipping and duties** | **about 103** (rev B: 143.71) |

### 2. Sensor board LSN-A-0002 rev A (new)
- **What:** a 37 x 21 mm board that sits on the Pi's GPIO pins 1 to 6 like a HAT, held by its socket J1
  and one 12 mm standoff, 12 mm above the Pi. A tongue reaches past the Pi's SD-card end into a sensor
  pod. One I2C bus: SHT40 (temperature, humidity, 0x44), BMP581 (pressure, 0x46), SGP40 (VOC, 0x59),
  an ID memory M24C02 (0x50), a 250 mA polyfuse, a power light and a spare Qwiic port J2. Power from
  the Pi's 3.3 V on pin 1; the Pi's own I2C pull-ups.
- **Heat:** the SGP40 at the neck of the tongue, the SHT40 and BMP581 at its tip behind a 1.6 mm slot;
  no copper pour on the neck or tongue.
- **Made:** by JLCPCB, Standard PCBA (the BMP581 is Standard only), ENIG, top side only, tented vias,
  Confirm Parts Placement on. The straight 2 x 3 socket J1 (ECJ-0008, Samtec SSQ-103-01-T-D, Mouser)
  is bought loose and soldered by the builder (assembly step 4).
- **Serial number (2026-12-11):** JLCPCB prints a serial number on each board's back, in a 10 x 2 mm box
  under "LSN-0003 rev A", at no charge. The traveller records it with the JLCPCB order number, and
  TP-002 writes both into the ID memory.
- **Where to look:** schematic `02_design/sensor_board/fab/LSN-A-0002_rev_A/LSN-A-0002_schematic_rev_A.pdf`;
  render `LSN-A-0002_top_rev_A.png` (same folder); `02_design/sensor_board/design_notes.md`; the board
  BOM `02_design/sensor_board/bom.csv`.
- **Checks:** DRC 0 errors, 0 unconnected, schematic parity clean against the private add-on's JLCPCB
  rules (via to any pad 0.20 mm), with 14 footprint-library warnings (outlines moved to the fabrication
  layer, expected); ERC 0. Independent review of the HAT: `LSN-A-0002_hat_review_rev_A.md` (findings
  ECR6-45 to ECR6-49, all fixed or kept as designed on kc's "Yes, fix them").
- **Requirements and risks:** REQ-001, REQ-003, REQ-008, REQ-015; RISK-004, RISK-015, RISK-016,
  RISK-017.

### 3. Housing: base LSN-0001 rev B and lid LSN-0002 rev B
- **What:** a vented base with a sensor pod past the Pi's SD-card end and a divider wall with a notch for
  the board's neck; the Pi on one M2.5 screw and the 12 mm standoff, into inserts in two diagonal
  bosses; openings for the mini-HDMI and both micro-USB. A snap-on lid (lip with four half-round
  bumps, as rev B) with vents, an opening over J2 and a hole over the power light.
- **Why the same part numbers:** kc, 2026-12-10: "It really should just be a rev of the first sensor
  pod, rev B, for the housing lid and base." They are not interchangeable with rev A, so this needs
  deviation DEV-004 (`deviations/DEV-004.md`), approved with this package.
- **Given up:** the memory card can only be reached with the lid and the board off (kc, 2026-12-10:
  "Past SD end, lose SD access"; ECR6-38).
- **Never released and retired:** the tray, body and lid drafts LSN-0004 to LSN-0006, the plate
  LSN-0008, and the first rev C models LSN-0007 and LSN-0009. They are in Fusion's Obsolete folder;
  their part numbers are not reused.
- **Checks:** every part grounded or on joints; interference checked one pair at a time: only the
  inserts' intended press fit. CAD BOM against `bom.csv`: matches except B4, the socket (ECR6-41).
- **Requirements and risks:** REQ-007 (100 x 50 x 50 mm), RISK-001, RISK-005, RISK-013.

### 4. Bill of materials
- **Added:** A3 the sensor board LSN-A-0002 (JLCPCB), B4 the socket ECJ-0008 (Mouser), H3 the
  standoff HWS-0006.
- **Removed:** the Qwiic SHIM ECM-0003, the SHT40 and SGP40 Qwiic boards ECM-0001 and ECM-0002, the
  Qwiic cables ECW-0001.
- **Kept:** the Pi ECM-0004, the memory card ECX-0001, the wall supply ECP-0001, inserts HWN-0007,
  screw HWB-0003 (steel; kc, 2026-12-11: "metal is fine actually, not ideal, don't change anything").
- **New supplier:** JLCPCB, approved 2026-12-11 on its ISO 9001:2015 certificate (lab repository
  `suppliers.csv`, PR #8). Every other part comes from an approved supplier, as before.
- **Where to look:** `03_build_package/LSN-A-0001-A01_bom_rev_C.csv`.

### 5. Requirements
- **REQ-007** (size): 100 x 100 x 100 mm to **100 x 50 x 50 mm** (kc, 2026-12-08: "we want it smaller").
- **REQ-008** (assembly): reworded from the builder's side: hand tools, and at most hand-soldering
  through-hole connectors; every surface-mount part arrives fitted (ECR6-35, kc).
- **REQ-001 and REQ-013:** back to their rev B wording after the second sensors were dropped.
- **Every requirement that rev C touches** is marked "not verified (ECR-006)", keeping its rev B result,
  until the B002 units are tested.

### 6. Risks
- **Reopened for the new design:** RISK-001 (heat from the Pi), RISK-004 (supply of the custom board),
  RISK-005 (assembly mistakes), RISK-013 (airflow to the VOC sensor). Their controls now describe the
  HAT design (updated 2026-12-12; they still described the earlier stacked design).
- **Added:** RISK-015 (one I2C fault stops every reading, as in rev B), RISK-016 (the heated SGP40
  warms the other sensors), RISK-017 (the board fails in use: the whole board is replaced).
- **Where to look:** `01_requirements/risks.csv`.

### 7. Tests and test tools
- **TP-002:** step 1 scans for 0x44, 0x46, 0x50 and 0x59; step 2 writes the ID memory; steps 3 to 7
  test one sensor each with the rev B limits; step 5 (new) measures the SGP40 heater's effect on the
  temperature (at most 0.5 °C); step 4 records the offset from a room reference.
- **bringup.py** (A06): reads the BMP581 by its registers (Bosch's start-up sequence) and writes the
  ID memory. **Not yet run on a board** (ECR6-4, ECR6-43): the first B002 unit runs it, and a fault in
  it is a redline.
- **AN-001** (heat ratings) and **AN-002** (power) redone for the board: every part is rated above the
  44 °C worst case, and the board draws well under the polyfuse's 250 mA.
- **First-unit checks** in A04: the size (REQ-007), the lid's snap, the card through the divider, a
  Qwiic plug in J2, the socket seated with the board flat on the standoff.

### 8. Build package and user documents (all drafts, rebuilt 2026-12-11)

| Document | File | Checked by a person |
|---|---|---|
| Assembly instructions, 7 steps | `03_build_package/LSN-A-0001_assembly_instructions_rev_C.pdf` | not reviewed by a person |
| A01 BOM | `LSN-A-0001-A01_bom_rev_C.csv` | not reviewed by a person |
| A02 Make files: STL and .f3d of the base and lid, assembly STEP, the board's JLCPCB files | `LSN-A-0001-A02_make_files_rev_C.zip` | not reviewed by a person |
| A03 Test | `LSN-A-0001-A03_test_rev_C.pdf` | not reviewed by a person |
| A04 Traveller (with the board serial and order fields) | `LSN-A-0001-A04_traveller_rev_C.pdf` and `.csv` | not reviewed by a person |
| A06 Software: card preparation, `bringup.py` | `LSN-A-0001-A06_software_rev_C.zip` | not reviewed by a person |
| Operating and service guide | `04_user_documents/LSN-A-0001_operating_and_service_guide_rev_C.md` | not reviewed by a person |

After approval, the Fusion milestones (`<PN> rev X`, "ECR-006 approved for build") go on exactly the
versions above; if a design has changed since, it is re-exported and brought back first.

## Open items
- **Separate approvals, not in this one:** rulebook #86 (a custom part redesigned with its assembly
  takes a revision), rulebook #85 (PCBA and PCB as BOM categories) and playbook #40 (a new revision is
  built in the same Fusion design). ECR-006 already works this way.
- **After approval:** order the parts (purchasing records), put the Fusion milestones on the versions
  above, set the build document's status to "Approved for build", and open build B002.
- **Not checked by a person:** every document in the build package (table above). Please say which
  ones you have read, so the project page shows it.
