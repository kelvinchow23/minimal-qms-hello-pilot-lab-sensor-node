# Lab sensor node

![Lab sensor node, rev A](02_design/build_document/images/finished.png)

## What it is
A small box that sits on a bench or shelf in a lab and logs how the room's air changes over time:
temperature, relative humidity, barometric pressure and a VOC (volatile organic compound) air
quality index. A Raspberry Pi Zero 2 W reads two sensor boards and logs a reading every 5 seconds.

## Why build one
- **To explain a result.** When an experiment drifts, the log shows whether the room changed at the
  same time: a temperature swing, a humidity change, a solvent spike near an instrument.
- **Cheap and quick.** About CA$144 in parts, two printed parts and seven assembly steps.
- **No soldering.** The boards plug together with ready-made cables; the only tools are a soldering
  iron for the heat-set inserts, a screwdriver and a 3D printer.
- **Everything is here.** Instructions, parts list, print files, test procedure and the results from
  the two units already built.

It is for monitoring only. It is not a certified safety or gas alarm, and it is not a calibrated
instrument: use the change in a reading, not the number (see the
[operating and service guide](04_user_documents/LSN-A-0001_operating_and_service_guide_rev_A.md)).

![The two units from build B001](builds/B001/B001_both_units_labelled.jpg)

*The two units from the first build, B001.*

## Build one
Revision A was released on 2026-12-04 after two units were built and tested. Everything needed is in
[`03_build_package/`](03_build_package/):

| Step | File |
|---|---|
| 1. Order the parts | [Bill of materials (A01)](03_build_package/LSN-A-0001-A01_bom_rev_A_261204.csv) |
| 2. Print the housing | [Make files (A02)](03_build_package/LSN-A-0001-A02_make_files_rev_A_261204.zip): STL for the base and lid, plus the Fusion designs and a STEP of the assembly. PETG, any colour |
| 3. Assemble | [Assembly instructions](03_build_package/LSN-A-0001_assembly_instructions_rev_A_261204.pdf), 7 steps with pictures |
| 4. Record and test | [Traveller (A04)](03_build_package/LSN-A-0001-A04_traveller_rev_A_261204.pdf) and [test procedure (A03)](03_build_package/LSN-A-0001-A03_test_rev_A_261204.pdf); the test tool is [`bringup.py`](02_design/test_procedures/tools/bringup.py) |
| 5. Use it | [Operating and service guide](04_user_documents/LSN-A-0001_operating_and_service_guide_rev_A.md) |

## What it costs
Per unit, before tax and shipping, at public prices of 2026-11-24 to 2026-11-30, in CAD.

| Part | Qty | Cost |
|---|---|---|
| Raspberry Pi Zero 2 W, with header | 1 | 25.95 |
| microSD card (priced: a 64 GB card; any 16 GB or larger A1 card works and costs less) | 1 | 51.53 |
| BME280 sensor board (temperature, humidity, pressure), SparkFun Qwiic | 1 | 24.41 |
| SGP40 sensor board (VOC index), Adafruit | 1 | 21.53 |
| Qwiic SHIM (connects the sensors to the Pi, push-fit) | 1 | 2.81 |
| Qwiic cable, 100 mm | 2 | 2.74 |
| Wall power supply, 5 V, USB Micro-B, UL or CSA listed | 1 | 9.95 |
| Heat-set insert, M2, brass | 10 | 3.56 |
| Screw, M2 x 5 mm, nylon | 8 | 1.23 |
| Housing base and lid, 3D printed in PETG | 2 | not priced |
| **Total** | | **143.71** |

Suppliers, part numbers and links are in the [bill of materials](03_build_package/LSN-A-0001-A01_bom_rev_A_261204.csv).

## Key specs
- Measures temperature, humidity, pressure (BME280) and a VOC air-quality index (SGP40).
- Raspberry Pi Zero 2 W, Wi-Fi; wall-powered through a UL or CSA listed supply.
- 3D-printed PETG housing, about 95 x 72 x 26 mm; for indoor use, 15 to 35 °C, 20 to 80 %RH.
- The temperature reads about 4.5 to 6 °C above the room, because the Pi warms the housing.

Full list: `01_requirements/requirements.yaml`.

## Status

| | |
|---|---|
| Released revision | LSN-A-0001 rev A, 2026-12-04 (review [DR-004](02_design/reviews/DR-004/review.md)) |
| Units built | 2 (build B001, `builds/B001/`), both tested and in use |
| What is released | The hardware. The units run the bring-up tool `bringup.py`; the product software `lsn-node` is a separate item and is still a draft |
| Known limits | Restart after a power cut is set up but not yet tried; revision A as written (nylon screws) has not been built: B001 used steel screws (`deviations/DEV-002.md`) |
| Project tracker | https://kelvinchow23.github.io/minimal-qms-hello-pilot-lab-sensor-node/ |

## This project and minimalQMS
LSN is also the pilot used to build [minimalQMS](https://github.com/kelvinchow23/minimal-qms-rulebook):
the procedures were written and rewritten while it ran (`qms_rev` in `00_planning/plan.yaml` shows
each update). Its records follow the rules in force when they were made and are not reworked each
time a rule changes. Where a record falls short of a rule, it is logged as a nonconformance
(`nonconformance/`) instead of being backfilled, and problems with the rules themselves go in
`qms/qms-findings.csv`. Expect more of both here than in a product started under a finished QMS.

## Where things are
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

## Variants
<!-- One row per top assembly, once there is more than one. -->

## Scorecard
<!-- Agent and human time per activity, from 00_planning/scorecard.csv, after each iteration. -->

## History
<!-- Iterations, with links to their reviews and lessons learned. -->

---
Developed with [minimalQMS](https://github.com/kelvinchow23/minimal-qms-rulebook). Project code `LSN`.
