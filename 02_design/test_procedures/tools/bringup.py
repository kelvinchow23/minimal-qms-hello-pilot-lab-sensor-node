"""Hardware bring-up tool for TP-002 (LSN-A-0001). A test tool, not the product software.

Reads the BME280 (0x77) and SGP40 (0x59) once a second (the SGP40's VOC index needs a reading every
second and settles after about an hour: Sensirion SGP40 datasheet v1.2) and logs one CSV line every
5 s: time (UTC), temperature (C), humidity (%RH), pressure (hPa), VOC index. Each logged reading is the
latest one, not an average. With --url it also sends each logged reading to a server as JSON.

Install on the unit (Raspberry Pi OS with I2C enabled), once:
    python3 -m venv ~/venv
    ~/venv/bin/pip install adafruit-blinka adafruit-circuitpython-bme280 adafruit-circuitpython-sgp40 'gpiod>=2.2.2,<3'

Run:
    ~/venv/bin/python bringup.py --out bringup_<serial>.csv              # log every 5 s
    ~/venv/bin/python bringup.py --out bringup_<serial>.csv --every 10   # log every 10 s
    ~/venv/bin/python bringup.py --out bringup_<serial>.csv --url http://<server>:8080/reading
To keep it running after you log out:  nohup <the line above> &
Stop with Ctrl+C (or kill). `plot_log.py` draws one or more logs as a zoomable page.

A reading that cannot be sent is still logged; the failure is printed once a minute at most, and the
tool carries on. No server address or credential belongs in this file or the repo (REQ-010).
"""
import argparse
import json
import socket
import sys
import time
import urllib.request
from datetime import datetime, timezone

import board
import adafruit_sgp40
from adafruit_bme280 import basic as adafruit_bme280

HEADER = "time,temperature_c,humidity_pct,pressure_hpa,voc_index"


def send(url, reading):
    req = urllib.request.Request(url, data=json.dumps(reading).encode(), headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=3).close()


def main():
    ap = argparse.ArgumentParser(description="LSN hardware bring-up logger (TP-002)")
    ap.add_argument("--every", type=float, default=5, help="seconds between logged readings (default 5)")
    ap.add_argument("--out", help="CSV file to append to (default: print only)")
    ap.add_argument("--url", help="also POST each logged reading as JSON to this address")
    ap.add_argument("--unit", default=socket.gethostname(), help="unit name sent with each reading (default: hostname)")
    a = ap.parse_args()

    i2c = board.I2C()
    bme = adafruit_bme280.Adafruit_BME280_I2C(i2c, address=0x77)  # SparkFun board default
    sgp = adafruit_sgp40.SGP40(i2c)                                 # fixed address 0x59
    out = open(a.out, "a", buffering=1) if a.out else None
    if out is None or out.tell() == 0:
        print(HEADER, file=out or sys.stdout, flush=True)
    last_log, last_warn = 0.0, 0.0
    while True:
        tick = time.monotonic()
        t, rh, p = bme.temperature, bme.humidity, bme.pressure
        voc = sgp.measure_index(temperature=t, relative_humidity=rh)   # every second, logged or not
        if tick - last_log >= a.every:
            last_log = tick
            now = datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")
            line = f"{now},{t:.2f},{rh:.2f},{p:.2f},{voc}"
            print(line, file=out or sys.stdout, flush=True)
            if a.url:
                try:
                    send(a.url, {"unit": a.unit, "t": now + "Z", "temperature_c": round(t, 2),
                                 "humidity_pct": round(rh, 2), "pressure_hpa": round(p, 2), "voc_index": voc})
                except OSError as err:
                    if tick - last_warn > 60:
                        last_warn = tick
                        print(f"{now} could not send to {a.url}: {err}", file=sys.stderr, flush=True)
        time.sleep(max(0.0, 1.0 - (time.monotonic() - tick)))


if __name__ == "__main__":
    main()
