# Thermal study: does the Pi warm the sensors? (LSN-A-0001 rev C)

2026-12-08. A first-pass heat-flow model, made during the ECR-006 design. It has not been checked against a CFD
run or a measurement of rev C.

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

## Limits

- A lumped model, not CFD. The ranking of the variants is more reliable than the absolute values.
- Steady state only. Warm-up time and the response to a change in the room are not modelled.
- The bench is a single equivalent coefficient. A metal bench and a wooden one would differ.

## Next

- A CFD check of the as-designed housing and the chosen variant: Ansys Fluent or Icepak (student licence, on
  this machine) with natural convection and radiation.
- The first rev C unit is measured beside a reference thermometer, as part of TP-002.

## Files

| File | What it is |
|---|---|
| `thermal.py` | the model; run with `python thermal.py` |
| `geom.json` | housing measurements read from Fusion |
| `thermal.json` | results |
| `sensor_rise.png` | the chart above |
