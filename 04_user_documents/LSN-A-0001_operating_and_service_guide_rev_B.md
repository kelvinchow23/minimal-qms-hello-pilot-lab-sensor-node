# LSN-A-0001 Lab sensor node: operating and service guide

| | |
|---|---|
| Product | `LSN-A-0001` rev `B` (change request ECR-005: documents only). The hardware is that of rev A, released 2026-12-04 (DR-004); units built to rev A need no change |
| Guide status | Rev B, issued 2026-12-07 with the release of rev B (ECR-005, kc). Rev A was issued 2026-12-04 with the release of rev A (DR-004, kc), as drafted. Changed in rev B: section 7 names the card preparation in appendix A06, which now exists; section 8 says where the test tool is. Two items are not confirmed and are marked so below |
| Human review | **Not reviewed by a person.** Written by the agent. kc, 2026-12-05: "i just opened the operating/servce manual for the first time (didnt even know it existed)" |
| Software it runs with | Bring-up tool `bringup.py` (hardware test). The product software `lsn-node` v0.1.1 is a separate item, still a draft |
| Written from | `requirements.yaml`, `risks.csv`, build B001 (travellers, redlines, `test_results.csv`, the 17.7 h logs of both units), `worklog.md`. Form: minimalQMS SOP-004-A08 (proposed in rulebook PR #61, newer than the minimalQMS revision this repo is pinned to; QMS finding Q38) |

## 1. What it is for
A small box that sits on a bench or shelf in a lab and shows how the room's air changes over
time: temperature, relative humidity, barometric pressure and a VOC (volatile organic compound)
air quality index. It is for spotting a change, such as a spike near an instrument, that might
explain a result.

## 2. What it is not for
- **Monitoring only. It is not a certified safety or gas alarm.** Do not rely on it to warn of a
  harmful exposure (RISK-014, REQ-015).
- It is not a calibrated instrument. Temperature, humidity and the VOC index are relative: use
  the change, not the number.

## 3. Warnings and conditions of use

| Condition or warning | Why | Label on the unit | Source |
|---|---|---|---|
| Monitoring only; not a safety or gas alarm | No certification, no alarm function | yes, on the bottom of the base, with the serial number | RISK-014, REQ-015, RL-010 |
| Temperature reads about 4.5 to 6 °C above the room, and humidity reads lower than the room for the same reason | Heat from the controller inside the enclosure reaches the sensor | no | RISK-001; B001 TP-002 step 3 |
| Do not compare the numbers of two units; compare each unit with itself | Two units side by side differed by 0.4 to 1.3 °C and under 1 %RH | no | B001 TP-002 step 8 |
| Wait about 1 hour after plugging in or moving the unit before using its readings | The temperature takes that long to settle; the VOC index reports nothing for the first 4 minutes | no | B001 logs |
| After the unit is handled, wait about 10 minutes | Temperature took 8 to 11 minutes to fall back after a hand was held over it; humidity and VOC recovered within 4 minutes | no | B001 TP-002 step 4 |
| The VOC index is relative to the recent past: about 100 means "as usual", higher means more than usual. It is not a concentration | How the sensor's index is calculated; overnight in a quiet room it drifted between about 30 and 100 | no | REQ-001; B001 logs |
| Indoors only, 15 to 35 °C, 20 to 80 %RH, no condensation. Free-standing; keep the vents clear and away from sun, air vents and warm equipment | Component ratings; the sensors need room air | no | REQ-006, RISK-013 |
| Use only the wall supply that came with the unit (5 V, UL or CSA listed) | Fire and shock risk from an unlisted supply | no | REQ-005, RISK-008 |
| Wi-Fi must be a 2.4 GHz network | The controller's radio has no 5 GHz band | no | B001 (RL-005) |
| No Wi-Fi password or other credential is written on the unit, in this guide or in the repo | Lab network security | no | REQ-010, RISK-006 |

## 4. Setting up and starting
1. Put the unit on a bench or shelf near what you want to watch, lid on, vents clear.
2. Plug in its wall supply. There is no switch. The green light on the controller comes on (seen with the
   lid off during the build; not confirmed that it shows with the lid on).
3. The unit joins the network it was set up with during the build. Its network name ends with its
   serial number in lower case, after the organization's prefix for its computers (the units of build B001:
   `sdl99-pi0-lsn-a-0001-261202a` and `sdl99-pi0-lsn-a-0001-261202b`).
4. Wait about 1 hour before using the readings.

## 5. Normal operation
- **Readings seen in build B001** (office, both units): 27 to 30 °C displayed with the room at
  about 23 °C; 22 to 33 %RH; pressure within 3 hPa of the nearest weather station corrected for
  height; VOC index 30 to 100 when nothing is happening.
- **What a real change looks like:** a hand over the vents for a minute raised humidity by more
  than 45 %RH and the VOC index by more than 130, both within about a minute, and temperature by
  nearly 2 °C. A room event raised both units' VOC index above 350 at the same moment.
- **Getting the data:** with the bring-up tool, readings are written to a CSV file on the unit
  (`bringup_<serial>.csv`) and copied off over the network. Sending readings to a server is the
  job of the product software `lsn-node`, which is not released yet.
- **After a power cut:** the unit starts again by itself, but the bring-up tool does not restart;
  it is started by hand. Restarting without help is part of `lsn-node`.

## 6. If something is wrong

| What you see | Likely cause | What to do |
|---|---|---|
| No green light | No power, or the SD card is missing or blank | Check the supply and the cable; then see Service |
| Light on, but the unit is not on the network | Network is 5 GHz only, the network details have changed, or the unit is out of range | Move it nearer the access point; set the network up again (Service) |
| On the network, but no readings | A sensor cable has come loose | Service: check both sensors answer |
| Temperature jumps or drifts after the unit was moved or touched | Normal | Wait: 10 minutes after handling, 1 hour after moving |
| VOC index sits high for a long time | Something in the room really is giving off vapour, or the unit is beside a source | Move the unit; remember it is not an alarm |

## 7. Service

| Task | When | Steps | Check afterwards |
|---|---|---|---|
| Set the SD card up again (operating system and network) | Card failed, or the network changed | Follow `card_preparation.md` in the build package (appendix A06); enter network details in Raspberry Pi Imager or on the unit, never in the repo. Done on both units in build B001 | TP-002 step 1: both sensors answer (0x59 and 0x77), then step 2: readings in range |
| Reseat a sensor cable | A sensor does not answer | Unplug the supply. Unsnap the lid, noting which way round it was (it fits two ways, finding B001-C3). Push the cable connectors home at both ends. Refit the lid | TP-002 steps 1 and 2 |
| Check the sensors for drift (lab vapours and dust change them slowly; RISK-012) | Every 6 months, and whenever a reading stops making sense. The interval is a first proposal, not from data | Put the unit beside a second unit or a room reference for 30 min and note the differences in temperature and humidity. Compare pressure with a nearby weather station (TP-002 step 6). Hold a hand over the vents for a minute (TP-002 step 4): temperature, humidity and the VOC index must rise and fall back. Write the date and the numbers in `builds/unit_history.csv` | A sensor that no longer responds, or whose difference from the reference has grown since the last check, is replaced (next row). There is no calibration against a known environment yet (future improvements FI-003, FI-006) |
| Replace a sensor board or the controller | Board failed, or the drift check says so | Not tried on a unit. The assembly instruction steps 2 to 5 in reverse, then forward; 2 screws per sensor board | All of TP-002 |

A change to a unit after release is entered in `builds/unit_history.csv`.

## 8. Software
- **Released with the hardware:** nothing runs by itself. The hardware is checked with the test tool
  `bringup.py` (reads both sensors and logs them), in appendix A06 of the build package with the card
  preparation steps.
- **Product software:** `lsn-node` (in `02_design/software/lsn-node/`, v0.1.1, draft, not yet run on
  a unit) will read the sensors, send each reading to a server and restart by itself. It is its
  own item with its own tests (ECR-003) and will name the hardware revision it runs on.

## 9. Disposal
Electronics recycling. Erase or destroy the SD card first: it holds the network details.
