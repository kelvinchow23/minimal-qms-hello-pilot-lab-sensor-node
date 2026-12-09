# LSN-A-0001 Lab sensor node: operating and service guide

| | |
|---|---|
| Product | `LSN-A-0001` rev `C` (change request ECR-006): the stacked unit, with the sensor board `LSN-A-0002` rev A. Units of rev A and B (LSN-A-0001-261202A and -261202B) keep the rev B guide |
| Guide status | Rev C, **draft** (ECR-006, not yet approved). Written before the first rev C unit was built: every number from use is marked "not yet measured", and build B002 fills them in |
| Human review | **Not reviewed by a person.** Written by the agent |
| Software it runs with | Bring-up tool `bringup.py` (hardware test). The product software `lsn-node` v0.1.1 is a separate item, still a draft, and does not read the rev C sensor board yet |
| Written from | `requirements.yaml`, `risks.csv`, the rev B guide and build B001, the ECR-006 design (`02_design/sensor_board/design_notes.md`), `worklog.md` |

## 1. What it is for
A small box that sits on a bench or shelf, or hangs on a wall, in a lab and shows how the room's air
changes over time: temperature, relative humidity, barometric pressure and a VOC (volatile organic
compound) air quality index. Each is measured by two sensors of different makes, logged separately,
so a sensor that fails or drifts shows against its partner. It is for spotting a change, such as a
spike near an instrument, that might explain a result.

## 2. What it is not for
- **Monitoring only. It is not a certified safety or gas alarm.** Do not rely on it to warn of a
  harmful exposure (RISK-014, REQ-015).
- It is not a calibrated instrument. Temperature, humidity and the VOC index are relative: use
  the change, not the number.

## 3. Warnings and conditions of use

| Condition or warning | Why | Label on the unit | Source |
|---|---|---|---|
| Monitoring only; not a safety or gas alarm | No certification, no alarm function | yes, on the bottom of the tray, with the serial number | RISK-014, REQ-015 |
| Temperature may read above the room, and humidity lower, by an amount not yet measured for rev C (rev B: 4.5 to 6 °C) | Heat from the controller and from the VOC sensors' heaters; rev C puts the sensors in their own chamber below the controller | no | RISK-001, RISK-016; TP-002 steps 4 and 5 |
| Do not compare the numbers of two units, or of the two sensors of a pair; compare each sensor with itself | Sensors of different makes differ by a fixed amount | no | REQ-013; TP-002 step 8 |
| Wait about 1 hour after plugging in or moving the unit before using its readings | The temperature takes that long to settle (rev B); the VOC index reports nothing for the first minutes | no | B001 logs |
| The VOC index is relative to the recent past: about 100 means "as usual", higher means more than usual. It is not a concentration. The second VOC reading, the BME688's gas resistance, falls when there is more VOC | How the sensors work | no | REQ-001 |
| Indoors only, 15 to 35 °C, 20 to 80 %RH, no condensation. On a bench or shelf, or hung on a wall from its two keyhole slots; keep the side vents clear and away from sun, air vents and warm equipment | Component ratings; the sensors need room air | no | REQ-006, RISK-013 |
| Use only the wall supply that came with the unit (5 V, UL or CSA listed) | Fire and shock risk from an unlisted supply | no | REQ-005, RISK-008 |
| The spare port on the end of the tray is for one Qwiic (3.3 V) sensor, drawing at most about 100 mA. Not for anything that needs 5 V | It shares the controller's 3.3 V supply through a 250 mA fuse on the sensor board | no | design notes |
| Wi-Fi must be a 2.4 GHz network | The controller's radio has no 5 GHz band | no | B001 (RL-005) |
| No Wi-Fi password or other credential is written on the unit, in this guide or in the repo | Lab network security | no | REQ-010, RISK-006 |

## 4. Setting up and starting
1. Put the unit on a bench or shelf near what you want to watch, lid on, side vents clear. To hang it on
   a wall: two pan-head screws (#6 or M3, head at most 3 mm high), 40 mm apart on a level line, left out
   about 2.5 mm from the wall; hang the unit on them by the keyhole slots in its bottom, the side with
   the USB sockets facing down.
2. Plug in its wall supply. There is no switch. The controller's green light shows through the small
   hole in the lid; it flickers while the controller is busy.
3. The unit joins the network it was set up with during the build. Its network name ends with its
   serial number in lower case, after the organization's prefix for its computers.
4. Wait about 1 hour before using the readings.

## 5. Normal operation
- **Readings:** not yet measured for rev C. Build B002 records them here (TP-002 steps 3 to 8): the
  offset of each temperature sensor from the room, and the difference within each pair.
- **What a real change looks like (rev B):** a hand over the vents for a minute raised humidity by more
  than 45 %RH and the VOC index by more than 130, both within about a minute, and temperature by
  nearly 2 °C.
- **Getting the data:** with the bring-up tool, readings of all six sensors are written to a CSV file on
  the unit (`bringup_<serial>.csv`) and copied off over the network. Sending readings to a server is the
  job of the product software `lsn-node`, which is not released yet.
- **After a power cut:** the unit starts again by itself, but the bring-up tool does not restart; it is
  started by hand. Restarting without help is part of `lsn-node`.

## 6. If something is wrong

| What you see | Likely cause | What to do |
|---|---|---|
| No green light through the lid | No power, or the SD card is missing or blank | Check the supply and the cable; then see Service |
| Light on, but the unit is not on the network | Network is 5 GHz only, the network details have changed, or the unit is out of range | Move it nearer the access point; set the network up again (Service) |
| On the network, but no sensor answers | The cable between the controller and the sensor board has come loose | Service: reseat the cable, then `bringup.py scan` |
| One sensor gives no readings, the others do | That sensor or its channel has failed; the others carry on (each is on its own channel) | Run `bringup.py scan`: it names the channel. Use the other sensor of the pair; replace the sensor board when convenient |
| The two sensors of a pair drift apart over weeks | One of them is drifting | Drift check (Service) |
| Temperature jumps or drifts after the unit was moved or touched | Normal | Wait: about 10 minutes after handling (rev B), 1 hour after moving |
| VOC index sits high for a long time | Something in the room really is giving off vapour, or the unit is beside a source | Move the unit; remember it is not an alarm |

## 7. Service

The unit opens in two places: the lid (snaps on, keyed so it fits one way only) gives the controller and
its card; the tray (three M3 hex screws from underneath, 2 mm key) gives the sensor board.

| Task | When | Steps | Check afterwards |
|---|---|---|---|
| Set the SD card up again (operating system and network) | Card failed, or the network changed | Follow `card_preparation.md` in the build package (appendix A06); enter network details in Raspberry Pi Imager or on the unit, never in the repo | TP-002 step 1: every channel answers as listed, then step 3: readings in range |
| Reseat the sensor cable | No sensor answers | Unplug the supply. Take the lid off and push the cable home in the Qwiic SHIM. Undo the three tray screws, lower the tray and push the cable home in the sensor board (J1). Refit the tray, then the lid | TP-002 steps 1 and 3 |
| Read the sensor board's identity | When a board is swapped or its history is in doubt | `bringup.py id` prints the serial number written at the build | The serial matches the traveller |
| Check the sensors for drift (lab vapours and dust change them slowly; RISK-012) | Every 6 months, and whenever a reading stops making sense. The interval is a first proposal, not from data | Note the difference within each pair (TP-002 step 8) and compare it with the last check. Put the unit beside a second unit or a room reference for 30 min. Compare both pressures with a nearby weather station (TP-002 step 7). Hold a hand over the side vents for a minute (TP-002 step 6). Write the date and the numbers in `builds/unit_history.csv` | A sensor that no longer responds, or whose difference from its partner has grown since the last check, means the sensor board is replaced (next row). There is no calibration against a known environment yet (future improvements FI-003, FI-006) |
| Replace the sensor board | Board failed, or the drift check says so | Not tried on a unit. Unplug the supply, undo the three tray screws, lower the tray, unplug the cable from J1, undo the two board screws; fit the new board the same way. Write its serial with `bringup.py id --write` | All of TP-002 |
| Replace the controller | Controller failed | Not tried on a unit. Lid off, lift the controller off the Qwiic SHIM cable, undo its four screws; the assembly instructions in reverse, then forward | All of TP-002 |

A change to a unit after release is entered in `builds/unit_history.csv`.

## 8. Software
- **Released with the hardware:** nothing runs by itself. The hardware is checked with the test tool
  `bringup.py` (reads each multiplexer channel on its own, reads and writes the board's ID memory, logs
  all six sensors), in appendix A06 of the build package with the card preparation steps.
- **Product software:** `lsn-node` (in `02_design/software/lsn-node/`, v0.1.1, draft) reads the rev A and
  B sensors only. Reading the rev C sensor board is a change to that item, outside ECR-006.

## 9. Disposal
Electronics recycling. Erase or destroy the SD card first: it holds the network details.
