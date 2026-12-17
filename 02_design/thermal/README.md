# Thermal study: does the Pi warm the sensors? (LSN-A-0001 rev C)

2026-12-08. A heat-flow model, checked with a coarse Ansys Fluent CFD run, made during the ECR-006 design. Neither
has been checked against a measurement of rev C.

**Status, 2026-12-09 (afternoon): this study is of an earlier design of rev C.** The design that went forward is the
stacked housing (base LSN-0007, the Pi on four 12 mm standoffs, a solid plate LSN-0008 above it, the 35 x 20 mm sensor
board on the plate, vent slots in every wall and an open top; LSN-A-0001 v46). Its heat was not modelled (kc: "Any
CFD study is probably going to be similar"; finding ECR6-24). The nearest modelled case is the flip in the table
below: the Pi in the lower chamber and the sensor board above it, which read 5.7 °C above room against 2.7 °C for the
raised design. The stacked housing differs from that case (no lid, the plate rather than a floor with a cable hole,
vents above the plate on all four walls), so it is not a prediction, only the closest number on record. The first rev
C unit measures the offset (TP-002 step 4).

![Sensor reading above room temperature for rev C and six design variants](sensor_rise.png)

## The question

Rev C stacks the Raspberry Pi Zero 2 W (about 0.5 to 1 W) in a chamber above the sensor board. The housing has
no fan. The question is whether the floor between the chambers keeps the Pi's heat away from the temperature
sensors under it. The unit lies flat on a bench.

The two rev B units (B001) read 4.5 to 6 °C above room. The cause was the Pi, which shared one chamber with the
sensors.

## Method

- **Model.** A steady-state network of thermal resistances (Python, numpy). Its nodes are the Pi, the air of
  each chamber, the shells, the floor between the chambers and the sensor board. Its links are convection,
  radiation and conduction.
- **Geometry.** Read from the Fusion assembly LSN-A-0001 v39 (`geom.json`):
  - outside size 72 × 45 × 34 mm;
  - 2 mm PETG floor;
  - the Pi 4.8 mm above the floor;
  - the sensor board 6.5 mm below it;
  - the open areas of the vents.
- **Unknowns.** The Pi's power, the inside and outside convection, the contact with the bench, the vent air
  exchange and the emissivity were each sampled across a plausible range, 400,000 draws in all.
- **Calibration.** The same model was built for rev B. Only the draws that reproduce rev B's measured 4.5 to
  6 °C were kept (94,559 of them). Those draws then predict rev C and the variants.
- **Reported value.** The sensor reading above room, as a median and a 10 to 90 % band over the kept draws.

## Results

| Design | Sensor reading above room, °C (median, 10–90 %) |
|---|---|
| Rev B, measured | 4.5 to 6 |
| Rev C as designed | 5.4 (4.2 to 7.3) |
| Pi raised 5 mm | 4.9 (3.8 to 6.7) |
| 3× the sensor-chamber vent area | 4.2 (3.1 to 6.0) |
| Aluminium foil tape on both faces of the floor | 3.1 (2.3 to 4.3) |
| Vented 4 mm gap under the floor, open to the room | 2.4 (1.8 to 3.4) |
| Vented gap and foil | 1.2 (0.8 to 1.9) |
| Vented gap, foil, Pi raised and 3× vents | 0.7 (0.5 to 1.2) |

Further results:
- **Pi under load.** At twice the idle power, rev C as designed reads 10.8 °C above room.
- **The sensors' own heat.** The SGP40 and BME688 heaters add about 0.4 °C.

## What it shows

- **Stacking alone does not help.** About half the Pi's heat goes down through the 4.8 mm gap, by radiation and
  through the still air. The floor runs about 14 °C above room and warms the sensor board below it.
- **The sensor chamber is poorly flushed.** Its side slots are all at one height, so there is no chimney effect.
  How much they exchange is the biggest uncertainty after the Pi's power.
- **The biggest gain is a vented air gap between the chambers.** Room air then carries the floor's heat away
  before it reaches the sensors. Low-emissivity foil cuts the radiation on top of that. The unit grows about
  5 mm taller and stays inside the 100 × 50 × 50 mm limit (REQ-007).

## CFD check (Ansys Fluent 2026 R1, Student)

![Temperature sections from Fluent: as designed, and with a vented gap and foil](cfd_sections.png)

The as-designed housing and the vented gap with foil were both solved in Ansys Fluent.

### Setup

- **Mesh.** A Cartesian mesh of the housing, voxelised from the rev C STLs (`cfd/vox.py`, `cfd/build.py`). It was
  written straight to a Fluent mesh file, with one cell zone per part (`cfd/mshwrite.py`).
- **Parts in the model.**
  - the PETG housing;
  - the Pi Zero 2 W board, with 0.75 W in its RP3A0 package;
  - the sensor board, with the SHT40, HDC3020, BME688 and LPS22HH as separate zones.
    (2026-12-09: the board now carries the SHT40, LPS22HH and SGP40 only. The zones are small and carry no heat,
    so the results stand; not run again.)
- **Physics.** Laminar natural convection (Boussinesq air), conduction in the solids, and surface-to-surface
  radiation (discrete ordinates).
- **Boundaries.**
  - The vents and ports are openings to a 27 °C room.
  - The outside of the housing loses heat at 5 W/m²K by convection, and by radiation at emissivity 0.9.
  - The base sits on a bench, modelled as 10 W/m²K.
  - For the foil, the floor faces get emissivity 0.05.
- **Solver.** Run in batch, set up through Fluent's Python settings interface (`cfd/fluent_case.py`).
- **Mesh size.** The runs used the coarse mesh: 2 × 2 × 1 mm cells, 29,000 to 34,000 cells. Finer meshes of
  134,000 and 333,000 cells were built. They were stopped before they finished: the RAM watchdog stopped Fluent
  when free memory on the shared machine fell below the limit (`cfd/watchdog.ps1`).
- **Convergence.** Both cases converged: the monitored temperatures changed by less than 0.01 °C over the last 50
  iterations (`cfd/*_hist.json`).

### Results

Temperature above room, Pi at 0.75 W:

| Case | SHT40 | HDC3020 | BME688 | LPS22HH | Sensor-chamber air | Pi package |
|---|---|---|---|---|---|---|
| As designed | 5.4 | 5.5 | 4.7 | 5.8 | 5.5 | 32 |
| Vented gap + foil | 2.4 | 2.5 | 2.2 | 2.6 | 2.5 | 34 |

### What the CFD adds

- **As designed.** It agrees with the network model's median (5.4 °C). It is no better than rev B.
- **The fix.** The vented gap with foil halves the rise, but it does not reach the network model's 1.2 °C. The
  gap air runs about 6.6 °C above room and moves at only about 2 mm/s.
- **Why the gap does less than expected.** A horizontal gap that is heated from above is stably stratified, so it
  barely ventilates itself. The network model assumed more air exchange through the gap than the CFD finds.
- **What a better fix needs.** A path that lets the warm air rise out of the gap: for example a gap that opens
  into a vertical slot or chimney on one side, a taller gap, or a gap that slopes.

### Concepts for the floor (same CFD, 2 × 1 × 1 mm cells)

Each concept was tried on a mesh 1 mm across the unit, fine enough to resolve a 3 mm chimney. The SHT40 reading is
above room, with the Pi at 0.75 W.

| Concept | SHT40 | Pi-chamber air |
|---|---|---|
| As designed (coarse mesh, above) | 5.4 | 10.9 |
| Vented gap + foil on the gap faces | 2.4 | 11.4 |
| Gap feeding a 3 mm chimney inside the y+ wall, exit in the lid (the Pi chamber's y+ slots closed) | 2.7 | 12.2 |
| Vented gap, cable hole in the lower floor sealed, foil on every floor face | 2.0 | 11.6 |
| The same, with sensor-chamber vents about twice as tall | 2.0 | 11.6 |
| The same, with low inlets along both long walls of the Pi chamber | 2.0 | 11.2 |

What the concepts show:
- **The chimney.** It does draw air through the gap, at about 6 mm/s instead of 2 mm/s. But closing the Pi
  chamber's side slots to feed it heats that chamber, so the sensors end up warmer.
- **Sealing the cable hole and adding foil.** These are the next real gain.
- **More vent area.** Bigger vents on either chamber change little. In still air at this size, the flow through
  the vents is weak and the Pi chamber stays about 11 °C above room. What is left reaches the sensors through the
  gap air (about 7 °C above room) and the shared walls.
- **Where this leaves the layout.** About 2 °C is the floor for passive changes to it. Below that needs less heat
  from the Pi (the result scales with its power) or a room with moving air. Any draft in a real lab lowers every
  number here.

### Least-effort changes (same mesh, 2026-12-09)

![SHT40 reading above room for each change](concepts.png)

kc asked for the least effort that improves the reading, without foil tape. He also asked for two of his own
ideas to be tried: taller standoffs, and the flip. The results:

| Change | SHT40 | Pi-chamber air |
|---|---|---|
| As designed | 5.4 | 10.9 |
| Cable hole in the floor sealed (grommet) | 5.7 | 11.0 |
| Flipped: the Pi in the lower chamber, the sensor board 4 mm under the vented lid, cable hole sealed | 5.7 | 15.3 |
| Flipped, with low inlets along both long walls of the sensor chamber | 5.8 | 15.3 |
| Pi power cut to 0.55 W in software (HDMI and LEDs off, lower CPU clock), housing as designed | 4.2 | 8.6 |
| Pi on standoffs 10 mm taller (Pi 14 mm above the floor; body 10 mm taller, 72 × 45 × 44 mm) | 2.7 | 9.2 |

What these show:
- **Raising the Pi works best.** It halves the offset with no new parts (the printed bosses and the body get
  taller; the screws stay the same), and it stays within REQ-007. The network model had predicted little from raising the Pi, because it treated
  radiation across the gap as independent of distance. In the CFD, though, a taller Pi chamber lets the Pi's
  heat rise to the lid and leave through its vents. The air warmed under the Pi no longer sits on the floor.
- **Flipping does not help when the unit lies flat.** The Pi chamber below runs hotter, its heat rises into the
  floor, and the floor warms the sensor chamber above. More vents on the sensor side change nothing.
- **The cable hole is not the cause.** Sealing it makes no difference.
- **Software can add to it.** Cutting the Pi's power helps in proportion to the power saved, and can be done on
  top of raising the Pi.

### The real CAD after the raise (2026-12-09)

kc chose the raise ("Yes, raise it"). It was modelled in Fusion (LSN-0005 Body v2, LSN-A-0001 v41), and the CFD was
run again on the exported make files, on the same mesh (case `ycad`, 71,280 cells, converged):

| Sensor | Above room, °C |
|---|---|
| SHT40 | 2.71 |
| HDC3020 | 2.74 |
| BME688 | 2.38 |
| LPS22HH | 2.87 |
| Pi package (RP3A0) | 30.9 |
| Pi-chamber air | 9.1 |

This agrees with the earlier estimate for the raise (2.72 °C at the SHT40), so the CAD has what the study assumed: about
half the offset of the design before the raise (5.4 °C). The first rev C unit checks it against a reference thermometer
(TP-002).

## Limits

- **Network model.** It is lumped, not CFD. Its ranking of the variants is more reliable than its absolute values.
- **CFD mesh.** It is coarse: the 2.5 mm vent slots are one or two cells wide. A finer mesh would sharpen the
  numbers, but is unlikely to change the conclusion.
- **Geometry.**
  - The Pi's heat is all in its package.
  - The Pi's other parts, the Qwiic cable and the Qwiic SHIM are left out.
  - The cable hole through the floor is modelled as open.
- **Steady state only.** Warm-up time and the response to a change in the room are not modelled.
- **The bench.** It is a single coefficient. A metal bench and a wooden one would differ.

## Next

- For the stacked housing: measure the first unit beside a reference thermometer (TP-002 step 4). If it reads well
  above the rev B units' 4.5 to 6 °C, or the design needs a number before the build, the CFD can be run on the v46
  make files (finding ECR6-24; ask before starting Ansys).

- Done: the Pi is raised 10 mm in the CAD, and the CFD of the real CAD gives 2.7 °C at the SHT40. Optionally trim the
  Pi's power in software; measure the first unit against a reference thermometer (TP-002).
- Measure the first rev C unit beside a reference thermometer, as part of TP-002.

## Files

| File | What it is |
|---|---|
| `thermal.py` | the model; run with `python thermal.py` |
| `geom.json` | housing measurements read from Fusion |
| `thermal.json` | results |
| `sensor_rise.png` | the network-model chart |
| `cfd_sections.png` | the Fluent temperature sections |
| `concepts.png` | the SHT40 reading for each least-effort change |
| `cfd/` | the CFD scripts (mesh, Fluent setup, RAM watchdog, plots) and the convergence logs |
