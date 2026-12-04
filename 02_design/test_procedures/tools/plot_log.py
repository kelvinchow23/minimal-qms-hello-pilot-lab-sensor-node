"""Plot bring-up logs as one zoomable page: python plot_log.py OUT.html LOG.csv [LOG.csv ...]

Each LOG.csv is a bringup.py log (time, temperature_c, humidity_pct, pressure_hpa, voc_index; time in UTC).
Writes one HTML page with four stacked charts (temperature, humidity, pressure, VOC index) sharing a time
axis, one line per log. Drag to zoom, scroll to zoom, double-click to reset; the slider at the bottom pans.
Readings are averaged into 5 s steps to keep the page small. The page is a view, not a record: the CSVs are.
Needs an internet connection when opened (it loads the plotting library from a CDN).
"""
import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

STEP_S = 5
LOCAL = timezone(timedelta(hours=-5), "EST")   # Toronto in winter; change for another site or season
COLS = [("temperature_c", "Temperature (°C)"), ("humidity_pct", "Relative humidity (%)"),
        ("pressure_hpa", "Pressure (hPa)"), ("voc_index", "VOC index")]
COLOURS = ["#1f6feb", "#d1242f", "#1a7f37", "#9a6700"]


def read(path):
    """-> ([local time strings], {column: [values]}) averaged into STEP_S buckets."""
    buckets = {}
    for row in csv.DictReader(open(path, encoding="utf-8", newline="")):
        try:
            t = datetime.fromisoformat(row["time"]).replace(tzinfo=timezone.utc)
            vals = [float(row[c]) for c, _ in COLS]
        except (ValueError, KeyError, TypeError):
            continue
        key = int(t.timestamp()) // STEP_S
        b = buckets.setdefault(key, [0, [0.0] * len(COLS)])
        b[0] += 1
        b[1] = [a + v for a, v in zip(b[1], vals)]
    keys = sorted(buckets)
    times = [datetime.fromtimestamp(k * STEP_S, LOCAL).strftime("%Y-%m-%d %H:%M:%S") for k in keys]
    series = {c: [round(buckets[k][1][i] / buckets[k][0], 2) for k in keys] for i, (c, _) in enumerate(COLS)}
    return times, series


def main():
    out, logs = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
    traces = []
    for n, log in enumerate(logs):
        name = log.stem.replace("bringup_", "")
        times, series = read(log)
        for i, (c, _) in enumerate(COLS):
            traces.append({"x": times, "y": series[c], "name": name, "legendgroup": name, "showlegend": i == 0,
                           "type": "scattergl", "mode": "lines", "line": {"width": 1.3, "color": COLOURS[n % 4]},
                           "xaxis": "x", "yaxis": "y" if i == 0 else f"y{i + 1}"})
    gap, h = 0.04, (1 - 0.04 * 3) / 4
    layout = {"hovermode": "x unified", "margin": {"l": 70, "r": 20, "t": 50, "b": 30}, "height": 900,
              "title": {"text": "Bring-up logs: " + ", ".join(l.stem.replace("bringup_", "") for l in logs)
                                + f" (times {LOCAL.tzname(None)}, {STEP_S} s averages)", "font": {"size": 15}},
              "legend": {"orientation": "h", "y": 1.04, "x": 1, "xanchor": "right"},
              "xaxis": {"anchor": f"y{len(COLS)}", "rangeslider": {"visible": True, "thickness": 0.05},
                        "rangeselector": {"buttons": [
                            {"count": 10, "label": "10 min", "step": "minute", "stepmode": "backward"},
                            {"count": 1, "label": "1 h", "step": "hour", "stepmode": "backward"},
                            {"count": 6, "label": "6 h", "step": "hour", "stepmode": "backward"},
                            {"step": "all", "label": "all"}]}}}
    for i, (_, title) in enumerate(COLS):
        top = 1 - i * (h + gap)
        layout["yaxis" if i == 0 else f"yaxis{i + 1}"] = {"domain": [top - h, top], "title": {"text": title},
                                                         "fixedrange": False, "automargin": True}
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' "
            "content='width=device-width,initial-scale=1'><title>Bring-up logs</title>"
            "<script src='https://cdnjs.cloudflare.com/ajax/libs/plotly.js/2.35.2/plotly.min.js'></script>"
            "<style>body{font-family:system-ui,sans-serif;margin:8px;background:#fff;color:#111}p{font-size:13px;margin:4px 8px}</style>"
            "</head><body><p>Drag to zoom in, scroll to zoom, double-click to reset. The strip at the bottom pans. "
            "Click a name in the legend to hide that unit.</p><div id='p'></div><script>"
            f"Plotly.newPlot('p',{json.dumps(traces, separators=(',', ':'))},{json.dumps(layout)},"
            "{scrollZoom:true,responsive:true,displaylogo:false});</script></body></html>")
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} kB) from {len(logs)} log(s)")


if __name__ == "__main__":
    main()
