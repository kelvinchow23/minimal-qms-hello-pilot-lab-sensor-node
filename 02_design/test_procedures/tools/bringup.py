"""Hardware bring-up tool for TP-002 (LSN-A-0001 rev C, sensor board LSN-A-0002). A test tool, not the
product software.

Rev C: one sensor for each reading and an ID memory on the sensor board, all on one I2C bus (ECR-006):

    0x44  SHT40    temperature, humidity
    0x50  M24C02   board ID memory
    0x59  SGP40    VOC index
    0x5C  LPS22HH  pressure
    the spare Qwiic port J2 is on the same bus (nothing expected unless something is plugged in)

Rev A and B units (BME280 at 0x77 and SGP40 at 0x59) are still read by `log`: the tool looks for the
rev C sensors first. Not yet run on a rev C board (written 2026-12-09, before the first board
arrived); the first build checks it, and a fault in it is a redline.

Install on the unit (Raspberry Pi OS with I2C enabled), once:
    python3 -m venv ~/venv
    ~/venv/bin/pip install adafruit-blinka 'gpiod>=2.2.2,<3' adafruit-circuitpython-sht4x \
        adafruit-circuitpython-lps2x adafruit-circuitpython-sgp40 adafruit-circuitpython-bme280

Run:
    ~/venv/bin/python bringup.py scan                         # what answers on the bus
    ~/venv/bin/python bringup.py id                           # read the board ID memory
    ~/venv/bin/python bringup.py id --write LSN-A-0002-261215A # write it once, then read it back
    ~/venv/bin/python bringup.py log --out bringup_<serial>.csv              # log every 5 s
    ~/venv/bin/python bringup.py log --out bringup_<serial>.csv --no-voc     # SGP40 not read
    ~/venv/bin/python bringup.py log --out bringup_<serial>.csv --url http://<server>:8080/reading
To keep it running after you log out:  nohup <the line above> &
Stop with Ctrl+C (or kill). `plot_log.py` draws one or more logs as a zoomable page.

`log` reads every sensor once a second (the SGP40's VOC index needs a reading every second and
settles after about an hour: Sensirion SGP40 datasheet v1.2) and logs one CSV line every 5 s: the
latest reading of each sensor, not an average. A sensor that does not answer leaves its columns
empty and is tried again the next second; the failure is printed once a minute at most. With
--no-voc the SGP40 is not read, so its heater stays off (TP-002, RISK-016).
With --url each logged reading is also sent to a server as JSON. No server address or credential
belongs in this file or the repo (REQ-010).
"""
import argparse
import json
import socket
import sys
import time
import urllib.request
from datetime import datetime, timezone

import board

EXPECTED = {0x44: "SHT40", 0x50: "ID memory M24C02", 0x59: "SGP40", 0x5C: "LPS22HH"}
REV_C = {0x44, 0x5C}            # sensors only rev C has
EEPROM_ADDR, EEPROM_PAGE = 0x50, 16
ID_LEN = 64   # bytes kept for the ID text (the memory holds 256)

COLS = ["sht40_t_c", "sht40_rh_pct", "lps22hh_p_hpa", "lps22hh_t_c", "sgp40_raw", "sgp40_voc_index"]
COLS_B = ["temperature_c", "humidity_pct", "pressure_hpa", "voc_index"]   # rev A and B header


def now_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")


def scan(i2c):
    while not i2c.try_lock():
        pass
    try:
        return i2c.scan()
    finally:
        i2c.unlock()


def cmd_scan(i2c):
    found = scan(i2c)
    bad = 0
    for addr, name in EXPECTED.items():
        ok = addr in found
        bad += 0 if ok else 1
        print(f"{hex(addr)} {name:17s} {'ok' if ok else 'FAIL: not found'}")
    extra = [a for a in found if a not in EXPECTED]
    if extra:
        print(f"also found: {' '.join(hex(a) for a in extra)}  (only expected if something is plugged into J2)")
    print("scan:", "pass" if not bad else f"FAIL ({bad})")
    return 1 if bad else 0


def ee_read(i2c, start, n):
    buf = bytearray(n)
    while not i2c.try_lock():
        pass
    try:
        i2c.writeto_then_readfrom(EEPROM_ADDR, bytes([start]), buf)
    finally:
        i2c.unlock()
    return bytes(buf)


def ee_write(i2c, start, data):
    for off in range(0, len(data), EEPROM_PAGE):   # one page at a time; start is page-aligned
        chunk = data[off:off + EEPROM_PAGE]
        while not i2c.try_lock():
            pass
        try:
            i2c.writeto(EEPROM_ADDR, bytes([start + off]) + chunk)
        finally:
            i2c.unlock()
        time.sleep(0.01)   # write cycle 5 ms max (M24C02-W datasheet)


def cmd_id(i2c, text):
    if text:
        data = text.encode("ascii")
        if len(data) >= ID_LEN:
            print(f"FAIL: ID text longer than {ID_LEN - 1} characters")
            return 1
        ee_write(i2c, 0, data + bytes(ID_LEN - len(data)))
    raw = ee_read(i2c, 0, ID_LEN)
    got = raw.split(b"\0")[0].decode("ascii", "replace") if raw[0] not in (0x00, 0xFF) else ""
    print(f"ID memory: {got or '(empty)'}")
    if text:
        print("id:", "pass" if got == text else "FAIL (read back differs)")
        return 0 if got == text else 1
    return 0


class Sensors:
    """Rev C: one driver per sensor. A driver that fails to start is tried again later."""

    def __init__(self, i2c, voc=True):
        self.i2c = i2c
        self.voc = voc
        self.dev = {}
        self.last_warn = {}

    def _make(self, key):
        if key == "sht40":
            import adafruit_sht4x
            return adafruit_sht4x.SHT4x(self.i2c)
        if key == "lps22hh":
            import adafruit_lps2x
            return adafruit_lps2x.LPS22(self.i2c, address=0x5C)
        if key == "sgp40":
            import adafruit_sgp40
            return adafruit_sgp40.SGP40(self.i2c)

    def _warn(self, key, err):
        t = time.monotonic()
        if t - self.last_warn.get(key, -1e9) > 60:
            self.last_warn[key] = t
            print(f"{now_utc()} {key} not read: {err}", file=sys.stderr, flush=True)

    def _get(self, key, fn):
        try:
            if key not in self.dev:
                self.dev[key] = self._make(key)
            return fn(self.dev[key])
        except (OSError, RuntimeError, ValueError) as err:
            self.dev.pop(key, None)
            self._warn(key, err)
            return None

    def read(self):
        r = dict.fromkeys(COLS)
        v = self._get("sht40", lambda d: d.measurements)
        if v:
            r["sht40_t_c"], r["sht40_rh_pct"] = v
        v = self._get("lps22hh", lambda d: (d.pressure, d.temperature))
        if v:
            r["lps22hh_p_hpa"], r["lps22hh_t_c"] = v
        if self.voc:
            # SGP40 humidity compensation from the SHT40, else none
            t, rh = r["sht40_t_c"], r["sht40_rh_pct"]
            if t is not None:
                v = self._get("sgp40", lambda d: (d.raw, d.measure_index(temperature=t, relative_humidity=rh)))
            else:
                v = self._get("sgp40", lambda d: (d.raw, None))
            if v:
                r["sgp40_raw"], r["sgp40_voc_index"] = v
        return r


class SensorsB:
    """Rev A and B: BME280 at 0x77 and SGP40 at 0x59."""

    def __init__(self, i2c):
        import adafruit_sgp40
        from adafruit_bme280 import basic as adafruit_bme280
        self.bme = adafruit_bme280.Adafruit_BME280_I2C(i2c, address=0x77)
        self.sgp = adafruit_sgp40.SGP40(i2c)

    def read(self):
        t, rh, p = self.bme.temperature, self.bme.humidity, self.bme.pressure
        return {"temperature_c": t, "humidity_pct": rh, "pressure_hpa": p,
                "voc_index": self.sgp.measure_index(temperature=t, relative_humidity=rh)}


def fmt(v):
    if v is None:
        return ""
    return f"{v:.2f}" if isinstance(v, float) else str(v)


def send(url, reading):
    req = urllib.request.Request(url, data=json.dumps(reading).encode(), headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=3).close()


def cmd_log(i2c, a):
    if REV_C & set(scan(i2c)):
        sensors, cols = Sensors(i2c, voc=not a.no_voc), COLS
    else:
        print("no SHT40 or LPS22HH on the bus: reading a rev A or B unit (BME280, SGP40)", file=sys.stderr)
        sensors, cols = SensorsB(i2c), COLS_B
    out = open(a.out, "a", buffering=1) if a.out else None
    if out is None or out.tell() == 0:
        print(",".join(["time"] + cols), file=out or sys.stdout, flush=True)
    last_log, last_warn = -1e9, -1e9
    while True:
        tick = time.monotonic()
        r = sensors.read()   # every second, logged or not
        if tick - last_log >= a.every:
            last_log = tick
            now = now_utc()
            print(",".join([now] + [fmt(r[c]) for c in cols]), file=out or sys.stdout, flush=True)
            if a.url:
                try:
                    send(a.url, dict({"unit": a.unit, "t": now + "Z"},
                                     **{c: (round(v, 2) if isinstance(v, float) else v) for c, v in r.items()}))
                except OSError as err:
                    if tick - last_warn > 60:
                        last_warn = tick
                        print(f"{now} could not send to {a.url}: {err}", file=sys.stderr, flush=True)
        time.sleep(max(0.0, 1.0 - (time.monotonic() - tick)))


def main():
    ap = argparse.ArgumentParser(description="LSN hardware bring-up tool (TP-002)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan", help="what answers on the sensor bus")
    p = sub.add_parser("id", help="read, or write once and read back, the sensor board ID memory")
    p.add_argument("--write", metavar="TEXT", help="text to store, e.g. the board serial number")
    p = sub.add_parser("log", help="log every sensor")
    p.add_argument("--every", type=float, default=5, help="seconds between logged readings (default 5)")
    p.add_argument("--out", help="CSV file to append to (default: print only)")
    p.add_argument("--url", help="also POST each logged reading as JSON to this address")
    p.add_argument("--unit", default=socket.gethostname(), help="unit name sent with each reading (default: hostname)")
    p.add_argument("--no-voc", action="store_true", help="do not read the SGP40 (its heater stays off)")
    a = ap.parse_args()
    i2c = board.I2C()
    if a.cmd == "scan":
        return cmd_scan(i2c)
    if a.cmd == "id":
        return cmd_id(i2c, a.write)
    return cmd_log(i2c, a)


if __name__ == "__main__":
    sys.exit(main())
