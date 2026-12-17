# Lab sensor node

**[Project tracker](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/)**: where the project stands, what is next and what needs a decision, with links to every record. It follows the work in progress on each branch.

![Lab sensor node, LSN-A-0001](02_design/build_document/images/finished.png)

The lab sensor node (LSN-A-0001) logs the temperature, relative humidity, barometric pressure and
VOC (volatile organic compound) index of room air. A Raspberry Pi Zero 2 W reads a BME280 and an
SGP40 sensor board inside a 3D-printed housing and logs a reading every 5 seconds.

The measurements are relative and intended for monitoring: the unit is not calibrated, and it is
not a safety or gas alarm.

## Build
Revision B, released 2026-12-07 (change request ECR-005). It changes documents only: the hardware is that of
revision A, released 2026-12-04
([LSN-A-0001-revA](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/releases/tag/LSN-A-0001-revA)).
The build package is in [`03_build_package/`](03_build_package/), and the same files are attached to the release
[LSN-A-0001-revB](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/releases/tag/LSN-A-0001-revB).
The documents were drafted by an AI agent. "Human review" says how far a person has checked each one,
as that person reported it.

| Document | File | Human review |
|---|---|---|
| Assembly instructions | [LSN-A-0001_assembly_instructions_rev_B_261207.pdf](03_build_package/LSN-A-0001_assembly_instructions_rev_B_261207.pdf) | Rev A: reviewed in detail and used (two units built from it, 16 corrections folded in). Rev B changes (tools, print note, card preparation): not reviewed in detail (kc, approving rev B: "I assume your rev documents will be correct") |
| A01 Bill of materials | [LSN-A-0001-A01_bom_rev_B_261207.csv](03_build_package/LSN-A-0001-A01_bom_rev_B_261207.csv) | Rev A: used (parts for two units ordered from it). Rev B changes (the Purchasing column, the screw line): not reviewed by a person |
| A02 Make files (print plate, STL, Fusion designs, STEP) | [LSN-A-0001-A02_make_files_rev_B_261207.zip](03_build_package/LSN-A-0001-A02_make_files_rev_B_261207.zip) | Used: the plate in it is the one both housings of build B001 were printed from. Its README: not reviewed by a person |
| A03 Test procedure | [LSN-A-0001-A03_test_rev_B_261207.pdf](03_build_package/LSN-A-0001-A03_test_rev_B_261207.pdf) | Not run as written by a person: the agent judged the units from their logs (`deviations/DEV-001.md`). Review not stated |
| A04 Build traveller | [LSN-A-0001-A04_traveller_rev_B_261207.pdf](03_build_package/LSN-A-0001-A04_traveller_rev_B_261207.pdf) | Rev A: used (filled for two units, by the agent from the builder's answers). Rev B change (the size check names the calipers): not reviewed by a person |
| A06 SD card preparation and hardware test tools | [LSN-A-0001-A06_software_rev_B_261207.zip](03_build_package/LSN-A-0001-A06_software_rev_B_261207.zip) | **Not reviewed by a person**, and not followed as written: its commands were run on both units of build B001, in a different order |
| Operating and service guide | [LSN-A-0001_operating_and_service_guide_rev_B.md](04_user_documents/LSN-A-0001_operating_and_service_guide_rev_B.md) | **Not reviewed by a person.** Written by the agent from the build and test records |

## Tools and equipment
- 3D printer that prints PETG
- Heat-set insert tool with an M2 tip, at most 9 mm wide over the 20 mm above the tip
- Phillips #0 precision screwdriver, or a 1.5 mm hex key, to suit the screws bought
- Computer with Raspberry Pi Imager and a microSD card reader
- Wi-Fi network for the unit

No soldering of electronics: the boards connect with ready-made cables.

## Bill of materials (BOM)
Cost per unit in CAD, before tax and shipping, at public prices of 2026-11-24 to 2026-11-30.
Suppliers and part numbers are in [A01](03_build_package/LSN-A-0001-A01_bom_rev_B_261207.csv).

| Part | Qty | Cost |
|---|---|---|
| Raspberry Pi Zero 2 W, with header | 1 | 25.95 |
| microSD card, 16 GB or larger, A1 or better (priced: 64 GB) | 1 | 51.53 |
| BME280 sensor board, SparkFun SEN-15440 | 1 | 24.41 |
| SGP40 sensor board, Adafruit 4829 | 1 | 21.53 |
| Qwiic SHIM for Raspberry Pi, SparkFun DEV-15794 | 1 | 2.81 |
| Qwiic cable, 100 mm | 2 | 2.74 |
| Wall power supply, 5 V, 2.5 A, USB Micro-B, UL or CSA listed | 1 | 9.95 |
| Heat-set insert, M2, brass | 10 | 3.56 |
| Screw, M2 x 5 or 6 mm, nylon or stainless (priced: nylon) | 8 | 1.23 |
| Housing base and lid, 3D printed, PETG | 2 | not priced |
| **Total** | | **143.71** |

## Specifications
- Temperature, relative humidity and barometric pressure: Bosch BME280 on the
  [SparkFun SEN-15440](https://www.sparkfun.com/products/15440) board.
- VOC index: Sensirion SGP40 on the [Adafruit 4829](https://www.adafruit.com/product/4829) board.
- Controller: Raspberry Pi Zero 2 W, Wi-Fi; sensors connected over I2C through a
  [SparkFun Qwiic SHIM](https://www.sparkfun.com/products/15794).
- Power: 5 V wall supply, USB Micro-B.
- Housing: 3D-printed PETG, about 95 x 72 x 26 mm.
- Environment: indoor, 15 to 35 °C, 20 to 80 %RH.
- Temperature reads about 4.5 to 6 °C above room temperature, from the controller's heat inside the housing.

Requirements: `01_requirements/requirements.yaml`.

## Design verification
Each requirement, how it was verified and the result. Source: `01_requirements/requirements.yaml`.
This project releases the hardware: the assembled unit, tested with a hardware bring-up test. The software
that logs readings to a server (`lsn-node`) is a separate item, not released; its requirements are listed
for completeness and are not claimed by this release.

<!-- verification:start (written by tools/lifecycle.py from requirements.yaml; do not edit by hand) -->
**Hardware: in scope of this release. 4 of 10 verified.**

| ID | Requirement | Verified by | Result |
|---|---|---|---|
| REQ-001 | The unit measures air temperature, relative humidity, barometric pressure and a VOC (volatile organic compound) air quality index. | test: TP-002 (hardware bring-up: sensors found, readings) | **not verified (ECR-006)**: Rev B: pass, both units, TP-002 steps 1 to 3. To verify again on the ECR-006 unit |
| REQ-003 | Readings respond to real changes, for relative monitoring: with a hand held over the sensor vents for about a minute, temperature, relative humidity and the VOC index each rise visibly in the log, and fall back toward their earlier values after the hand is taken away; pressure is within ±5 hPa of a nearby public weather station, compared at the same altitude (station or sea-level pressure). | test: TP-002 | **not verified (ECR-006)**: Rev B: pass, both units, TP-002 as changed by ECR-004; the first results against the stricter G2 limits failed and are kept (DEV-001). To verify again on the ECR-006 unit |
| REQ-005 | The unit runs from wall (mains) power through a plug-in supply that is CSA or UL listed, and has no battery. | inspection: A04 first-unit check: UL or CSA mark on the wall supply (supplier listing: PiShop SKU 1260 "UL listed") | pass: cULus mark seen on the supply, kc 2026-12-03 |
| REQ-006 | The unit works indoors at 15 to 35 °C and 20 to 80 %RH non-condensing, free-standing on a bench or shelf, without fixing. | analysis: AN-001 (component ratings) | pass: By analysis of component ratings, at G2 |
| REQ-007 | An enclosure holds all boards and cables so the unit can be picked up and moved as one piece, with the sensors open to room air. | inspection: A04 first-unit check: assembled unit within the REQ-007 limit (calipers) | **not verified (ECR-006)**: Rev B: pass, measured with calipers EQ-002, first unit. Rev C design (ECR-006): 90.5 x 36 x 28.5 mm in the CAD (vented housing with lid and the sensor board as a HAT, LSN-A-0001 v55); to measure on the first rev C unit |
| REQ-008 | The builder assembles the unit with hand tools: plugging in and screwing down parts, and at most hand-soldering through-hole connectors. | review: Review of the ECR-006 change: every surface-mount part arrives fitted; the only soldering in the assembly instructions is through-hole connectors. Rev B: DR-003 | **not verified (ECR-006)**: Rev B: pass, by review at G2. Rev C design (sensor board as a HAT, 2026-12-10): the builder solders the sensor board's socket J1 (six through-hole joints, on the bench, step 4), kc 2026-12-10: "Yeah, leave J1 off; we can buy this." Meets the requirement as reworded (ECR6-35, decided by kc); for review at the ECR-006 approval |
| REQ-010 | No Wi-Fi password or other credential is stored in the product repo or the build package; it is entered on each unit. | review: DR-003 | pass: By review at G2 |
| REQ-013 | Every unit built passes the REQ-003 response test by itself. | test: TP-002 | **not verified (ECR-006)**: Rev B: pass, both units, TP-002 as changed by ECR-004 (DEV-001). To verify again on the ECR-006 unit |
| REQ-014 | The Wi-Fi radio is on a board that carries ISED (Canada) and FCC certification. | review: documents: FCC grant 2ABCB-RPIZ2 and ISED certificate 20953-RPIZ2 (AN-001 sources, DR-003) | pass: By review of the radio's certificates at G2 |
| REQ-015 | The README and the build package state that the unit is a monitoring device and not a certified safety or gas alarm. | review: DR-003 | **not verified (ECR-006)**: Rev B: pass, by review at G2; the label and the guide carry the statement. To verify again on the ECR-006 unit |

**Software: not in scope of this release (a separate item). 0 of 5 verified.**

| ID | Requirement | Verified by | Result |
|---|---|---|---|
| REQ-002 | The unit takes a reading of each quantity in REQ-001 at least every 10 s, with no gap longer than 10 s over a 1 h continuous run. | test: Software item lsn-node: TP-001 and TP-004; hardware capability AN-002 | **not verified**: Belongs to the software item lsn-node, which is not released (ECR-003) |
| REQ-004 | The unit sends every reading over the lab Wi-Fi (which uses an enterprise login; Tailscale is available) to a server (local or cloud, chosen in design), with its quantity, unit and timestamp. | test: Software item lsn-node: TP-001; hardware capability AN-002 (certified Wi-Fi radio) | **not verified**: Belongs to the software item lsn-node, which is not released (ECR-003) |
| REQ-009 | After power is applied, after a power cut, or after a Wi-Fi drop, the unit resumes REQ-002 and REQ-004 within 2 min without anyone touching it, each time over 3 power cuts and 3 Wi-Fi drops. | test: Software item lsn-node: TP-003 | **not verified**: Belongs to the software item lsn-node, which is not released (ECR-003) |
| REQ-011 | Each reading's timestamp is within 1 s of network time. | test: Software item lsn-node: TP-001 | **not verified**: Belongs to the software item lsn-node, which is not released (ECR-003) |
| REQ-012 | The unit runs for 72 h continuously with no gap longer than 10 s in the readings received by the server and no one touching it. | test: Software item lsn-node: TP-004 | **not verified**: Belongs to the software item lsn-node, which is not released (ECR-003) |
<!-- verification:end -->

## Status

| | |
|---|---|
| Released revision | LSN-A-0001 rev B, 2026-12-07 (change request ECR-005, documents only). Rev A: 2026-12-04 (review [DR-004](02_design/reviews/DR-004/review.md)) |
| In work | Rev C, change request ECR-006, approved for build by kc on 2026-12-14 (DR-005), in [pull request #45](https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/pull/45): a vented housing of about 91 x 36 x 29 mm (a base with the Pi on one screw and one standoff, a sensor pod past its SD-card end, and a snap-on lid) and its own 37 x 21 mm sensor board, LSN-A-0002, a small HAT on the Pi's GPIO pins 1 to 6 and the standoff, with one sensor for each reading on one I2C bus (SHT40 temperature and humidity, BMP581 pressure, SGP40 VOC), an ID memory and a spare Qwiic port. The builder solders the board's socket (six joints). Planned build: 5 units (B002). Nothing about rev C is released or ordered yet; the B002 order is next |
| Units built | 2 (build B001, `builds/B001/`) |
| Scope of the release | Hardware, with the card preparation and the test tool [`bringup.py`](02_design/test_procedures/tools/bringup.py) needed to test it (A06). The product software `lsn-node` is a draft |
| Known limits | Restart after a power cut has not been tested. Both units have steel screws (`deviations/DEV-002.md`); the nylon screw shown in the pictures has not been fitted to a unit. From rev B the BOM allows either |
| Project tracker | [Project lifecycle tracker](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/) |

![Units LSN-A-0001-261202A and LSN-A-0001-261202B, build B001](builds/B001/B001_both_units_labelled.jpg)

## Lessons learned and future improvements
From build B001 and its tests. The list, with sources, is [`02_design/future_improvements.csv`](02_design/future_improvements.csv).

| ID | Observation | Suggested change |
|---|---|---|
| FI-001 | The lid fits the base in two orientations and nothing shows which is correct | Key the lid to one orientation |
| FI-002 | The temperature sensor reads 4.5 to 6 °C above room temperature, and humidity reads low, because the controller heats the sensor | Move the sensor away from the controller, or separate it with a wall and its own vent |
| FI-003 | Readings are relative; a unit cannot be aligned with a reference instrument | Per-unit offsets set against calibrated equipment |
| FI-004 | The unit records changes but does not report them | A warning when a reading changes sharply (software) |

## Repository contents
The folders are numbered in the order the work is done. The [project tracker](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/) shows the same
content in the same order, read from these files.

| Folder | Contents | In the tracker |
|---|---|---|
| [`00_planning/`](00_planning/) | Development plan and gate dates (`plan.yaml`), gate requirements, change requests (`ecrs.csv`), time scorecard (`scorecard.csv`) | [00 Planning](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#planning) |
| [`01_requirements/`](01_requirements/) | Requirements with their verification results (`requirements.yaml`), risk register (`risks.csv`) | [01 Requirements](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#requirements) |
| [`02_design/`](02_design/) | Design reviews and their findings (`reviews/`), sources of the build document (`build_document/`), redlines (`build_document/redlines/`), test procedures, analyses and test tools (`test_procedures/`), software draft (`software/`), future improvements | [02 Design](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#design) |
| [`03_build_package/`](03_build_package/) | The released build documents: assembly instructions, A01 to A04 and A06 | [03 Build package](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#package) |
| [`04_user_documents/`](04_user_documents/) | Operating and service guide | [04 User documents](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#user) |
| [`builds/`](builds/) | One folder per build: build record, order sheet, travellers, test results, logs, photos, release record | [Builds](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#builds) |
| [`purchasing/`](purchasing/) | Orders as placed and their requisitions | [All records](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#records) |
| [`nonconformance/`](nonconformance/), [`deviations/`](deviations/) | What did not follow the design or the procedures, and what was decided | [Nonconformances and deviations](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#problems) |
| [`qms/`](qms/) | Forms the records are made from; findings about the procedures themselves | [All records](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#records) |
| [`tools/`](tools/) | Scripts that write the tracker and the marked-up redline documents | |
| [`worklog.md`](worklog.md) | Session log | [All records](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#records) |

Approved suppliers, equipment (EQ numbers) and printer qualifications are kept in a private lab
repository and cited here by name or number.

The records use many kinds of numbers (REQ, RISK, DR, NC, RL, ...). The
[key to the numbers](https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/lifecycle.html#key)
says what each one is and where its list is kept.

### Redlines
Corrections found while building the first two units, marked in red on the documents the build
started from. The released documents under [Build](#build) include all of them.

| Marked-up document | |
|---|---|
| Assembly instructions | [LSN-A-0001_assembly_instructions_rev_A_redlined.pdf](02_design/build_document/redlines/LSN-A-0001_assembly_instructions_rev_A_redlined.pdf) |
| A03 Test procedure | [LSN-A-0001-A03_test_rev_A_redlined.pdf](02_design/build_document/redlines/LSN-A-0001-A03_test_rev_A_redlined.pdf) |
| A04 Build traveller | [LSN-A-0001-A04_traveller_rev_A_redlined.pdf](02_design/build_document/redlines/LSN-A-0001-A04_traveller_rev_A_redlined.pdf) |

---
Developed with [minimalQMS](https://github.com/kelvinchow23/minimal-qms-rulebook). Project code `LSN`.
