"""Hardware bring-up tool for TP-002 (LSN-A-0001 rev C, sensor board LSN-A-0002). A test tool, not the
product software.

Rev C: six sensors and an ID memory on the sensor board, each on its own channel of a TCA9548A
I2C multiplexer at 0x70 (RISK-015). The tool opens one channel at a time, so a sensor that fails or
holds its channel shows on that channel only and the others still read.

    ch 0  LPS22HH  0x5C  pressure
    ch 1  SHT40    0x44  temperature, humidity
    ch 2  spare Qwiic port J2 (nothing expected unless something is plugged in)
    ch 3  HDC3020  0x44  temperature, humidity
    ch 4  BME688   0x76  temperature, humidity, pressure, gas resistance
    ch 5  SGP40    0x59  VOC index
    ch 6  M24C02   0x50  board ID memory
    ch 7  not used

Rev A and B units (no multiplexer; BME280 at 0x77 and SGP40 at 0x59) are still read by `log`: the
tool looks for the multiplexer first. Not yet run on a rev C board (written 2026-12-08, before the
first board arrived); the first build checks it, and a fault in it is a redline.

Install on the unit (Raspberry Pi OS with I2C enabled), once:
    python3 -m venv ~/venv
    ~/venv/bin/pip install adafruit-blinka 'gpiod>=2.2.2,<3' adafruit-circuitpython-tca9548a \
        adafruit-circuitpython-sht4x adafruit-circuitpython-hdc302x adafruit-circuitpython-lps2x \
        adafruit-circuitpython-bme680 adafruit-circuitpython-sgp40 adafruit-circuitpython-bme280

Run:
    ~/venv/bin/python bringup.py scan                         # each channel on its own: what answers
    ~/venv/bin/python bringup.py id                           # read the board ID memory
    ~/venv/bin/python bringup.py id --write LSN-A-0002-261215A # write it once, then read it back
    ~/venv/bin/python bringup.py log --out bringup_<serial>.csv              # log every 5 s
    ~/venv/bin/python bringup.py log --out bringup_<serial>.csv --no-voc     # VOC sensors not read
    ~/venv/bin/python bringup.py log --out bringup_<serial>.csv --url http://<server>:8080/reading
To keep it running after you log out:  nohup <the line above> &
Stop with Ctrl+C (or kill). `plot_log.py` draws one or more logs as a zoomable page.

`log` reads every sensor once a second (the SGP40's VOC index needs a reading every second and
settles after about an hour: Sensirion SGP40 datasheet v1.2) and logs one CSV line every 5 s: the
latest reading of each sensor, not an average. A sensor that does not answer leaves its columns
empty and is tried again the next second; the failure is printed once a minute at most. With
--no-voc the SGP40 and the BME688 are not read, so their heaters stay off (TP-002, RISK-016).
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

MUX = 0x70
CHANNELS = {0: ("LPS22HH", 0x5C), 1: ("SHT40", 0x44), 2: ("spare port J2", None), 3: ("HDC3020", 0x44),
            4: ("BME688", 0x76), 5: ("SGP40", 0x59), 6: ("ID memory M24C02", 0x50), 7: ("not used", None)}
EEPROM_CH, EEPROM_ADDR, EEPROM_PAGE = 6, 0x50, 16
ID_LEN = 64   # bytes kept for the ID text (the memory holds 256)

COLS = ["sht40_t_c", "sht40_rh_pct", "hdc3020_t_c", "hdc3020_rh_pct", "lps22hh_p_hpa", "lps22hh_t_c",
        "bme688_t_c", "bme688_rh_pct", "bme688_p_hpa", "bme688_gas_ohm", "sgp40_raw", "sgp40_voc_index"]
COLS_B = ["temperature_c", "humidity_pct", "pressure_hpa", "voc_index"]   # rev A and B header


def now_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")


def has_mux(i2c):
    while not i2c.try_lock():
        pass
    try:
        return MUX in i2c.scan()
    finally:
        i2c.unlock()


def open_mux(i2c):
    import adafruit_tca9548a
    return adafruit_tca9548a.TCA9548A(i2c, address=MUX)


def scan_channel(ch):
    while not ch.try_lock():
        pass
    try:
        return [a for a in ch.scan() if a != MUX]
    finally:
        ch.unlock()


def cmd_scan(i2c):
    if not has_mux(i2c):
        print("FAIL: no multiplexer at 0x70 (rev C sensor board not seen: check the cable to J1)")
        return 1
    while not i2c.try_lock():
        pass
    try:
        i2c.writeto(MUX, bytes([0]))       # every channel off
        base = [a for a in i2c.scan()]
    finally:
        i2c.unlock()
    print(f"all channels off: {' '.join(hex(a) for a in base)}  (expected: 0x70 only)")
    bad = 0 if base == [MUX] else 1
    tca = open_mux(i2c)
    for n, (name, want) in CHANNELS.items():
        try:
            found = scan_channel(tca[n])
        except OSError as err:
            found, note = [], f"error {err}"
        else:
            note = ""
        if want is None:
            ok = True if n == 2 else not found
        else:
            ok = found == [want]
        bad += 0 if ok else 1
        exp = hex(want) if want else ("anything plugged into J2" if n == 2 else "nothing")
        print(f"ch {n} {name:17s} found {' '.join(hex(a) for a in found) or '-':12s} expected {exp:24s} "
              f"{'ok' if ok else 'FAIL'} {note}")
    print("scan:", "pass" if not bad else f"FAIL ({bad})")
    return 1 if bad else 0


def ee_read(ch, start, n):
    buf = bytearray(n)
    while not ch.try_lock():
        pass
    try:
        ch.writeto_then_readfrom(EEPROM_ADDR, bytes([start]), buf)
    finally:
        ch.unlock()
    return bytes(buf)


def ee_write(ch, start, data):
    for off in range(0, len(data), EEPROM_PAGE):   # one page at a time; start is page-aligned
        chunk = data[off:off + EEPROM_PAGE]
        while not ch.try_lock():
            pass
        try:
            ch.writeto(EEPROM_ADDR, bytes([start + off]) + chunk)
        finally:
            ch.unlock()
        time.sleep(0.01)   # write cycle 5 ms max (M24C02-W datasheet)


def cmd_id(i2c, text):
    ch = open_mux(i2c)[EEPROM_CH]
    if text:
        data = text.encode("ascii")
        if len(data) >= ID_LEN:
            print(f"FAIL: ID text longer than {ID_LEN - 1} characters")
            return 1
        ee_write(ch, 0, data + bytes(ID_LEN - len(data)))
    raw = ee_read(ch, 0, ID_LEN)
    got = raw.split(b"\0")[0].decode("ascii", "replace") if raw[0] not in (0x00, 0xFF) else ""
    print(f"ID memory: {got or '(empty)'}")
    if text:
        print("id:", "pass" if got == text else "FAIL (read back differs)")
        return 0 if got == text else 1
    return 0


class Sensors:
    """Rev C: one driver per channel. A driver that fails to start is tried again later."""

    def __init__(self, i2c, voc=True):
        self.tca = open_mux(i2c)
        self.voc = voc
        self.dev = {}
        self.last_warn = {}

    def _make(self, key):
        if key == "sht40":
            import adafruit_sht4x
            return adafruit_sht4x.SHT4x(self.tca[1])
        if key == "hdc3020":
            import adafruit_hdc302x
            return adafruit_hdc302x.HDC302x(self.tca[3], address=0x44)
        if key == "lps22hh":
            import adafruit_lps2x
            return adafruit_lps2x.LPS22(self.tca[0], address=0x5C)
        if key == "bme688":
            import adafruit_bme680
            return adafruit_bme680.Adafruit_BME680_I2C(self.tca[4], address=0x76)
        if key == "sgp40":
            import adafruit_sgp40
            return adafruit_sgp40.SGP40(self.tca[5])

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
        v = self._get("hdc3020", lambda d: (d.temperature, d.relative_humidity))
        if v:
            r["hdc3020_t_c"], r["hdc3020_rh_pct"] = v
        v = self._get("lps22hh", lambda d: (d.pressure, d.temperature))
        if v:
            r["lps22hh_p_hpa"], r["lps22hh_t_c"] = v
        if self.voc:
            v = self._get("bme688", lambda d: (d.temperature, d.relative_humidity, d.pressure, d.gas))
            if v:
                r["bme688_t_c"], r["bme688_rh_pct"], r["bme688_p_hpa"], r["bme688_gas_ohm"] = v
            # SGP40 humidity compensation from the SHT40, else the HDC3020, else none
            t = r["sht40_t_c"] if r["sht40_t_c"] is not None else r["hdc3020_t_c"]
            rh = r["sht40_rh_pct"] if r["sht40_t_c"] is not None else r["hdc3020_rh_pct"]
            if t is not None:
                v = self._get("sgp40", lambda d: (d.raw, d.measure_index(temperature=t, relative_humidity=rh)))
            else:
                v = self._get("sgp40", lambda d: (d.raw, None))
            if v:
                r["sgp40_raw"], r["sgp40_voc_index"] = v
        return r


class SensorsB:
    """Rev A and B: BME280 at 0x77 and SGP40 at 0x59, no multiplexer."""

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
    if has_mux(i2c):
        sensors, cols = Sensors(i2c, voc=not a.no_voc), COLS
    else:
        print("no multiplexer at 0x70: reading a rev A or B unit (BME280, SGP40)", file=sys.stderr)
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
    sub.add_parser("scan", help="each multiplexer channel on its own: what answers")
    p = sub.add_parser("id", help="read, or write once and read back, the sensor board ID memory")
    p.add_argument("--write", metavar="TEXT", help="text to store, e.g. the board serial number")
    p = sub.add_parser("log", help="log every sensor")
    p.add_argument("--every", type=float, default=5, help="seconds between logged readings (default 5)")
    p.add_argument("--out", help="CSV file to append to (default: print only)")
    p.add_argument("--url", help="also POST each logged reading as JSON to this address")
    p.add_argument("--unit", default=socket.gethostname(), help="unit name sent with each reading (default: hostname)")
    p.add_argument("--no-voc", action="store_true", help="do not read the SGP40 and BME688 (their heaters stay off)")
    a = ap.parse_args()
    i2c = board.I2C()
    if a.cmd == "scan":
        return cmd_scan(i2c)
    if a.cmd == "id":
        return cmd_id(i2c, a.write)
    return cmd_log(i2c, a)


if __name__ == "__main__":
    sys.exit(main())
