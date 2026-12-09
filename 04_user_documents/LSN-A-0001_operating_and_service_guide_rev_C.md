# LSN-A-0001 Lab sensor node: operating and service guide

| | |
|---|---|
| Product | `LSN-A-0001` rev `C` (change request ECR-006): the stacked unit, with the sensor board `LSN-A-0002` rev A. Units of rev A and B (LSN-A-0001-261202A and -261202B) keep the rev B guide |
| Guide status | Rev C, **draft** (ECR-006, not yet approved). Written before the first rev C unit was built: every number from use is marked "not yet measured", and build B002 fills them in |
| Human review | **Not reviewed by a person.** Written by the agent |
| Software it runs with | Bring-up tool `bringup.py` (hardware test). The product software `lsn-node` v0.1.1 is a separate item, still a draft, and does not read the rev C sensor board yet |
| Written from | `requirements.yaml`, `risks.csv`, the rev B guide and build B001, the ECR-006 design (`02_design/sensor_board/design_notes.md`), `worklog.md` |

## 1. What it is for
A small box that sits on a bench or shelf in a lab and shows how the room's air changes over time:
temperature, relative humidity, barometric pressure and a VOC (volatile organic compound) air quality
index, one sensor for each. It is for spotting a change, such as a spike near an instrument, that might
explain a result.

## 2. What it is not for
- **Monitoring only. It is not a certified safety or gas alarm.** Do not rely on it to warn of a
  harmful exposure (RISK-014, REQ-015).
- It is not a calibrated instrument. Temperature, humidity and the VOC index are relative: use
  the change, not the number.

## 3. Warnings and conditions of use

| Condition or warning | Why | Label on the unit | Source |
|---|---|---|---|
| Monitoring only; not a safety or gas alarm | No certification, no alarm function | yes, on the underside of the base, with the serial number | RISK-014, REQ-015 |
| Temperature may read above the room, and humidity lower, by an amount not yet measured for rev C (rev B: 4.5 to 6 °C) | Heat from the controller below the plate and from the VOC sensor's heater | no | RISK-001, RISK-016; TP-002 steps 4 and 5 |
| Do not compare the numbers of two units; compare each unit with itself | Sensors differ from unit to unit by a fixed amount | no | REQ-013; TP-002 step 8 |
| Wait about 1 hour after plugging in or moving the unit before using its readings | The temperature takes that long to settle (rev B); the VOC index reports nothing for the first minutes | no | B001 logs |
| The VOC index is relative to the recent past: about 100 means "as usual", higher means more than usual. It is not a concentration | How the sensor works | no | REQ-001 |
| Indoors only, 15 to 35 °C, 20 to 80 %RH, no condensation. On a bench or shelf, flat; keep the vents and the open top clear, and away from sun, air vents and warm equipment | Component ratings; the sensors need room air | no | REQ-006, RISK-013 |
| The top is open: do not put anything on the unit or drop anything into it, and keep liquids away | The sensor board is exposed from above | no | finding ECR6-25 |
| Use only the wall supply that came with the unit (5 V, UL or CSA listed) | Fire and shock risk from an unlisted supply | no | REQ-005, RISK-008 |
| The spare port on the sensor board (J2, SPARE) is for one Qwiic (3.3 V) sensor, drawing at most about 100 mA. Not for anything that needs 5 V | It shares the controller's 3.3 V supply through a 250 mA fuse on the sensor board | no | design notes |
| Wi-Fi must be a 2.4 GHz network | The controller's radio has no 5 GHz band | no | B001 (RL-005) |
| No Wi-Fi password or other credential is written on the unit, in this guide or in the repo | Lab network security | no | REQ-010, RISK-006 |

## 4. Setting up and starting
1. Put the unit flat on a bench or shelf near what you want to watch, vents and top clear.
2. Plug in its wall supply (the micro-USB socket nearest the corner). There is no switch. The
   controller's green light shows through the vents at that end; it flickers while the controller is busy.
3. The unit joins the network it was set up with during the build. Its network name ends with its
   serial number in lower case, after the organization's prefix for its computers.
4. Wait about 1 hour before using the readings.

## 5. Normal operation
- **Readings:** not yet measured for rev C. Build B002 records them here (TP-002 steps 3 to 8): the
  offset of the temperature sensor from the room, and the difference between units.
- **What a real change looks like (rev B):** a hand over the vents for a minute raised humidity by more
  than 45 %RH and the VOC index by more than 130, both within about a minute, and temperature by
  nearly 2 °C.
- **Getting the data:** with the bring-up tool, readings of every sensor are written to a CSV file on
  the unit (`bringup_<serial>.csv`) and copied off over the network. Sending readings to a server is the
  job of the product software `lsn-node`, which is not released yet.
- **After a power cut:** the unit starts again by itself, but the bring-up tool does not restart; it is
  started by hand. Restarting without help is part of `lsn-node`.

## 6. If something is wrong

| What you see | Likely cause | What to do |
|---|---|---|
| No green light through the vents | No power, or the SD card is missing or blank | Check the supply and the cable; then see Service |
| Light on, but the unit is not on the network | Network is 5 GHz only, the network details have changed, or the unit is out of range | Move it nearer the access point; set the network up again (Service) |
| On the network, but no sensor answers | The cable between the controller and the sensor board has come loose, or one fault holds the shared bus (RISK-015) | Service: reseat the cable, then `bringup.py scan` |
| One sensor gives no readings, the others do | That sensor has failed | Run `bringup.py scan`: it lists what answers. Replace the sensor board when convenient |
| Readings drift against a second unit over weeks | A sensor is drifting | Drift check (Service) |
| Temperature jumps or drifts after the unit was moved or touched | Normal | Wait: about 10 minutes after handling (rev B), 1 hour after moving |
| VOC index sits high for a long time | Something in the room really is giving off vapour, or the unit is beside a source | Move the unit; remember it is not an alarm |

## 7. Service

The sensor board is reached from the open top (two Phillips screws, one plug). The controller is under
the plate: four flat-head screws (1.5 mm hex key) hold the plate to the standoffs. The SD card comes out
through the opening in the end wall without opening anything.

| Task | When | Steps | Check afterwards |
|---|---|---|---|
| Set the SD card up again (operating system and network) | Card failed, or the network changed | Unplug the supply. Take the card out through the end opening (fingernail or tweezers on its edge). Follow `card_preparation.md` in the build package (appendix A06); enter network details in Raspberry Pi Imager or on the unit, never in the repo. Push the card back in, contacts down, until it is fully home | TP-002 step 1: every address answers as listed, then step 3: readings in range |
| Reseat the sensor cable | No sensor answers | Unplug the supply. Push the cable home in the sensor board (J1, beside the notch). If that does not help: undo the two board screws and the four plate screws, lift the plate, push the cable home in the Qwiic SHIM, then refit | TP-002 steps 1 and 3 |
| Read the sensor board's identity | When a board is swapped or its history is in doubt | `bringup.py id` prints the serial number written at the build | The serial matches the traveller |
| Check the sensors for drift (lab vapours and dust change them slowly; RISK-012) | Every 6 months, and whenever a reading stops making sense. The interval is a first proposal, not from data | Put the unit beside a second unit or a room reference for 30 min and note the differences (TP-002 step 8); compare them with the last check. Compare the pressure with a nearby weather station (TP-002 step 7). Hold a hand over the top for a minute (TP-002 step 6). Write the date and the numbers in `builds/unit_history.csv` | A sensor that no longer responds, or whose difference has grown since the last check, means the sensor board is replaced (next row). There is no calibration against a known environment yet (future improvements FI-003, FI-006) |
| Replace the sensor board | Board failed, or the drift check says so | Not tried on a unit. Unplug the supply, unplug the cable from J1, undo the two board screws; fit the new board the same way, J1 to the notch. Write its serial with `bringup.py id --write` | All of TP-002 |
| Replace the controller | Controller failed | Not tried on a unit. Unplug the supply, take out the SD card, take the sensor board off (above), undo the four plate screws and lift the plate, unplug the cable from the SHIM, unscrew the four standoffs (4.5 mm nut driver); the assembly instructions in reverse, then forward | All of TP-002 |

A change to a unit after release is entered in `builds/unit_history.csv`.

## 8. Software
- **Released with the hardware:** nothing runs by itself. The hardware is checked with the test tool
  `bringup.py` (scans the bus, reads and writes the board's ID memory, logs every sensor), in appendix
  A06 of the build package with the card preparation steps.
- **Product software:** `lsn-node` (in `02_design/software/lsn-node/`, v0.1.1, draft) reads the rev A and
  B sensors only. Reading the rev C sensor board is a change to that item, outside ECR-006.

## 9. Disposal
Electronics recycling. Erase or destroy the SD card first: it holds the network details.
