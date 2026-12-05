# Lab sensor node

![Lab sensor node, LSN-A-0001 rev A](02_design/build_document/images/finished.png)

The lab sensor node (LSN-A-0001) logs the temperature, relative humidity, barometric pressure and
VOC (volatile organic compound) index of room air. A Raspberry Pi Zero 2 W reads a BME280 and an
SGP40 sensor board inside a 3D-printed housing and logs a reading every 5 seconds.

The measurements are relative and intended for monitoring: the unit is not calibrated, and it is
not a safety or gas alarm.

## Build
Revision A, released 2026-12-04. The build package is in [`03_build_package/`](03_build_package/).
The documents were drafted by an AI agent. "Human review" says how far a person has checked each one,
as that person reported it.

| Document | File | Human review |
|---|---|---|
| Assembly instructions | [LSN-A-0001_assembly_instructions_rev_A_261204.pdf](03_build_package/LSN-A-0001_assembly_instructions_rev_A_261204.pdf) | Reviewed in detail and used: two units built from it, 16 corrections folded in |
| A01 Bill of materials | [LSN-A-0001-A01_bom_rev_A_261204.csv](03_build_package/LSN-A-0001-A01_bom_rev_A_261204.csv) | Used: parts for two units ordered from it. The nylon screws were not fitted (steel used) |
| A02 Make files (STL, Fusion designs, STEP) | [LSN-A-0001-A02_make_files_rev_A_261204.zip](03_build_package/LSN-A-0001-A02_make_files_rev_A_261204.zip) | Used: both housings printed from the STL files |
| A03 Test procedure | [LSN-A-0001-A03_test_rev_A_261204.pdf](03_build_package/LSN-A-0001-A03_test_rev_A_261204.pdf) | Not run as written by a person: the agent judged the units from their logs (`deviations/DEV-001.md`). Review not stated |
| A04 Build traveller | [LSN-A-0001-A04_traveller_rev_A_261204.pdf](03_build_package/LSN-A-0001-A04_traveller_rev_A_261204.pdf) | Used: filled for two units, by the agent from the builder's answers |
| Operating and service guide | [LSN-A-0001_operating_and_service_guide_rev_A.md](04_user_documents/LSN-A-0001_operating_and_service_guide_rev_A.md) | **Not reviewed by a person.** Written by the agent from the build and test records |

## Tools and equipment
- 3D printer that prints PETG
- Heat-set insert tool with an M2 tip, at most 9 mm wide over the 20 mm above the tip
- Phillips #0 precision screwdriver
- Computer with Raspberry Pi Imager and a microSD card reader
- Wi-Fi network for the unit

No soldering of electronics: the boards connect with ready-made cables.

## Bill of materials (BOM)
Cost per unit in CAD, before tax and shipping, at public prices of 2026-11-24 to 2026-11-30.
Suppliers and part numbers are in [A01](03_build_package/LSN-A-0001-A01_bom_rev_A_261204.csv).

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
| Screw, M2 x 5 mm, pan head, nylon | 8 | 1.23 |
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

## Status

| | |
|---|---|
| Released revision | LSN-A-0001 rev A, 2026-12-04 (review [DR-004](02_design/reviews/DR-004/review.md)) |
| Units built | 2 (build B001, `builds/B001/`) |
| Scope of the release | Hardware. The units run the test tool [`bringup.py`](02_design/test_procedures/tools/bringup.py); the product software `lsn-node` is a draft |
| Known limits | Restart after a power cut has not been tested. Build B001 used steel screws in place of the nylon screws of rev A (`deviations/DEV-002.md`) |
| Project tracker | https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/ |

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
| What | Where |
|---|---|
| Plan, gates, ECR list | `00_planning/plan.yaml`, `00_planning/ecrs.csv` |
| Requirements and risks | `01_requirements/` |
| **Every review finding and its decision (what is still open)** | `02_design/reviews/findings.csv` |
| Review packages and minutes | `02_design/reviews/DR-nnn/` |
| Sources of the build document (steps, pictures, BOM source, make files) | `02_design/build_document/` |
| Test procedures, analyses, test tools | `02_design/test_procedures/` |
| Software (its own item) | `02_design/software/lsn-node/` |
| **The build document to build from** (instructions, A01 BOM, A02 make files, A03 tests, A04 traveller) | `03_build_package/` |
| **What to order for a build** (reqs per supplier, totals, stock, checklist) | `builds/B00n/order_sheet.md` (upload file per supplier beside it) |
| Filled travellers and test results | `builds/B00n/` |
| Orders as placed | `purchasing/purchases.csv`, `purchasing/requisitions/` |
| Approved suppliers, equipment (EQ-nnn), printer qualifications | the private lab repository (`minimal-qms-lab-private`), cited here by name or EQ number |
| Nonconformances (including records that missed a rule) | `nonconformance/NC-nnn.md` |
| Problems with minimalQMS itself | `qms/qms-findings.csv` |
| Session log and time | `worklog.md` |

---
Developed with [minimalQMS](https://github.com/kelvinchow23/minimal-qms-rulebook). Project code `LSN`.
