---
id: DR-004
gate: G3 + G4            # passed together at involvement "balanced" (plan.yaml); package and minutes in this one file
ecrs: [ECR-003, ECR-004]
prepared_by: design-agent (Claude Code, Claude Fable 5.2)
prepared_on: 2026-12-04
date: 2026-12-04          # the date of kc's decision
participants:
  humans: [kc]
  agents: ["design-agent (Claude Code, Claude Fable 5.2)"]
transcript: null          # not archived; decisions are quoted below
decision: approved        # approved / rejected / approved-with-actions, quoted below
---

# DR-004: G3 verified and G4 released, LSN-A-0001 rev A, build B001

Review copy (Claude Docs, commentable): https://claude.ai/artifact/RvRAr3aHdsobX3KitzBQet. This file is the record.

Drafted in one pass from the build records, at research/hobby rigour. No independent (fresh
agent) review was run for this gate.

## What this approves
1. **G3:** the hardware of LSN-A-0001 rev A is verified by build B001, and its build document
   (assembly instructions with A01 to A04, on PR #25) is released as rev A.
2. **G4:** units LSN-A-0001-261202A and LSN-A-0001-261202B are released for use as built, with
   deviations DEV-001, DEV-002 and DEV-003, and the operating and service guide goes with them.
3. The decisions pre-filled under "Decisions for kc" below.

Not covered: the product software `lsn-node` (its own item, ECR-003). The units run the bring-up
tool until it is released.

**Approval question:** *Approve DR-004: LSN-A-0001 rev A verified and released (G3), and units
LSN-A-0001-261202A and LSN-A-0001-261202B released as built with DEV-001 to DEV-003 (G4), with
the decisions pre-filled in this review?*

## Scope
| Item | Rev | Source |
|---|---|---|
| LSN-A-0001 Lab Sensor Node | A | Fusion LSN-A-0001 v34 |
| LSN-0001 Base, LSN-0002 Lid | A | Fusion LSN-0001 Base v8, LSN-0002 Lid v7 |
| Build document: assembly instructions, A01 BOM, A02 make files, A03 test, A04 traveller | A | `03_build_package/`, regenerated 2026-12-04 with redlines RL-002 to RL-016 folded in |
| Operating and service guide | A (draft) | `04_user_documents/LSN-A-0001_operating_and_service_guide_rev_A.md` |
| Build B001, 2 units | - | `builds/B001/` |

## What was built and tested
- **Built:** 2 units, 2026-12-02 and 2026-12-03, by kc. Both travellers: every step check, the
  final checks and the first-unit checks passed (26/26 build checks).
- **Tested:** TP-002 (hardware bring-up and sensor response) on both units, with 17.7 h of logs
  per unit. As first run, against the limits approved at G2, steps 4 and 8 failed and steps 5, 7
  and 9 were not run (`builds/B001/test_results.csv`, DEV-001). The requirements were then
  changed to relative monitoring (ECR-004, approved by kc 2026-12-04), and both units pass TP-002
  as it now stands. The original failing results are kept.
- **Changed during the build:** housing widened to 72 mm (B001-C2), 2 more inserts under the
  BME280 board (RL-008), 16 redlines to the documents, all folded in.

## Requirements
| Requirement | How | Result |
|---|---|---|
| REQ-001 measures temperature, humidity, pressure, VOC | TP-002 | pass, both units |
| REQ-003 readings respond and recover | TP-002 | pass, both units (as changed by ECR-004) |
| REQ-013 every unit responds by itself | TP-002 | pass, both units (as changed by ECR-004) |
| REQ-005 listed wall supply | first-unit check | pass (cULus mark, kc 2026-12-03) |
| REQ-007 enclosure, within 100 mm cube | first-unit check | pass (calipers EQ-002) |
| REQ-006 indoor range | analysis AN-001 | done at G2 |
| REQ-008, REQ-010, REQ-014, REQ-015 | review | done at G2 (DR-003); label and guide carry the "monitoring only" statement |
| REQ-002, REQ-004, REQ-009, REQ-011, REQ-012 (reading rate, sending, restart, time, 72 h) | software item `lsn-node`: TP-001, TP-003, TP-004 | **not verified**; not part of this release |

## Gate questions
| Question | Answer |
|---|---|
| Every test requirement tested on every unit? | Hardware: yes, both units. Software requirements: no (see above) |
| Every failure traced and resolved? | TP-002 steps 4 and 8: the limits were not what the product needs; resolved by ECR-004. First print failed: NC-004 |
| Test equipment fit for use? | Calipers EQ-002 for a size check with a wide margin; weather station EQ-003 as the pressure reference. Calibration status is in the lab repository and was not checked for this review |
| Anything pass but behave unexpectedly? | Yes, recorded: the sensor reads 4.5 to 6 C above the room (guide, FI-002); a VOC rise on both units at 07:41 on 2026-12-04 with no known cause (worklog) |
| Every build fix in the build document; units match it? | Fixes: yes (RL-002 to RL-016). Units differ in three recorded ways: DEV-001 (test), DEV-002 (steel screws), DEV-003 (heat sinks) |
| Released and tagged? | After approval: status "Released", Fusion milestones, tag `LSN-A-0001-revA` (asked separately) |
| Cost | CA$143.71 per unit before tax (the library's `bom_cost.py`, public prices, none older than 2026-11-24; checked at release 2026-12-04, not fetched again). **Corrected after the approval:** this row said CA$66.23 when kc approved. That was what build B001 cost in bought parts: it leaves out the Pi (25.95) and the SD card (51.53), which came from kc's stock. The row did not say so; CA$143.71 is the cost with every part bought. The cost is not one of the decisions |
| Units released and labelled? | Both labelled (serial number and "Monitoring only"). Release record drafted: `builds/B001/release.yaml` |
| What went well / wrong / where was the AI wrong? | Well: two working units in 11 days from scope; the documents were corrected from the build. Wrong: test limits were set at G1 without a basis (Q39); the first print failed on a slicer script error by the agent (NC-004); the housing was 4 mm too narrow for the insert tool (B001-C2); the agent's records missed the screw substitution and the heat sinks until kc said so |
| What should the next iteration change? | `02_design/future_improvements.csv`: FI-001 lid key, FI-002 sensor away from the Pi, FI-003 calibration offsets, FI-004 spike warning |
| Where did the human time go? | Not compiled: the work log has no human time for most days (NC-005). The scorecard is optional at "balanced" |

## Decisions for kc (pre-filled)
| # | Decision | Recommendation | Reason |
|---|---|---|---|
| 1 | Release rev A although both units differ from it (steel screws DEV-002, heat sinks DEV-003) | Yes | Both are recorded and approved; the units work. Rev A as written, with nylon screws and no heat sinks, has not been built: the next build confirms it |
| 2 | Release as hardware only, with five software requirements not verified | Yes | Agreed at G2 (ECR-003); the guide says what runs today |
| 3 | Nonconformances: NC-001 rework, NC-002 use as is, NC-003 rework, NC-004 scrap, NC-005 use as is | Accept all five as proposed | Each is a record or process gap, none affects the units; corrective actions are already in minimalQMS or the tools |
| 4 | Open findings: close G2R-7 (boards are held; traveller step 4 passed); carry B001-C1 to the traveller's next revision; B001-C3 is FI-001; G2R-3 stays with the software item | Accept | Nothing here blocks the release |
| 5 | Operating and service guide and the future improvements list: issue as drafted | Yes, with two items marked unconfirmed in the guide | Not confirmed: whether the green light shows with the lid on; replacing a sensor board has not been tried |

## Open items (not decisions)
- **Purchase lines P-0001 to P-0004** (Mouser, sensors, SHIM, cables): recorded as received
  2026-12-01, from kc's recollection (review copy, 2026-12-04: "i think it was received on tuesday
  this week"). Airtable has the four lines, ordered 2026-11-27, with no received date, so nothing
  confirms the day.
- **Scorecard** not compiled (optional at "balanced"). Human time for 2026-11-24, 2026-11-29,
  2026-12-03 and 2026-12-04 was filled in on 2026-12-04 from kc's answer (two of them guesses); there
  is no work log entry for 2026-11-25.
- **`bringup.py`** (kc, review copy: "then we should run the new script. please make sure we still
  have a continous log"): the 2026-12-04 version runs on unit A since 20:19 UTC on 2026-12-04,
  appending to the same log file. Unit B follows about an hour later, so one unit's VOC index stays
  valid through the change (the index starts again from 0 at a restart and takes about an hour to
  settle). See the work log for the gap in each log.

## Minutes
| # | Decision | Disposition | kc's words |
|---|---|---|---|
| 1 | Release with DEV-002 and DEV-003 | accepted as recommended | "I approve dr-004i have made my comments that's you have address" (the question names the pre-filled decisions) |
| 2 | Hardware only | accepted as recommended | as above |
| 3 | NC-001 to NC-005 | dispositions accepted as proposed | as above |
| 4 | Open findings | accepted as recommended | as above |
| 5 | Guide and future improvements | issued as drafted, two items unconfirmed | as above |

## Approval (SOP-001 §7)
- **Question asked:** see "Approval question" above.
- **Answer:** approved. kc: "I approve dr-004i have made my comments that's you have address"
- **By / when:** kc, 2026-12-04, about 15:53 EST, in the chat session with the design agent, after his three
  comments on the review copy were answered (open items above). Recorded by the agent; kc approves this record by
  merging PR #25.
- **Not done by this approval, asked separately:** Fusion milestones, the tag `LSN-A-0001-revA` with its GitHub
  Release, and merging.
