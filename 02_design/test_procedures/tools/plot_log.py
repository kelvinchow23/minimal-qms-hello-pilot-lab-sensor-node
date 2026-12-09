"""Plot bring-up logs as one zoomable page: python plot_log.py OUT.html LOG.csv [LOG.csv ...]

Each LOG.csv is a bringup.py log, time in UTC: a rev A or B log (temperature_c, humidity_pct, pressure_hpa,
voc_index) or a rev C log (one set of columns per sensor, e.g. sht40_t_c). Writes one self-contained HTML page
(no internet or library needed) with four stacked charts (temperature, humidity, pressure, VOC index) sharing
a time axis: one line per log, or for a rev C log one line per sensor (SHT40, HDC3020, LPS22HH, BME688, SGP40). Scroll to zoom, drag to pan,
double-click to reset. Readings are averaged into 5 s steps to keep the page small.
The page is a view, not a record: the CSVs are.
"""
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

STEP_S = 5
UTC_OFFSET_H = -5          # Toronto in winter (EST); change for another site or season
TZ_NAME = "EST"
COLS = [("temperature_c", "Temperature (°C)"), ("humidity_pct", "Relative humidity (%)"),
        ("pressure_hpa", "Pressure (hPa)"), ("voc_index", "VOC index")]
# rev C: sensor -> its column for each chart (None: that sensor does not measure it)
SENSORS_C = [("SHT40", ["sht40_t_c", "sht40_rh_pct", None, None]),
             ("HDC3020", ["hdc3020_t_c", "hdc3020_rh_pct", None, None]),
             ("LPS22HH", [None, None, "lps22hh_p_hpa", None]),
             ("BME688", ["bme688_t_c", "bme688_rh_pct", "bme688_p_hpa", None]),
             ("SGP40", [None, None, None, "sgp40_voc_index"])]

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Bring-up logs</title>
<style>
body{font-family:system-ui,sans-serif;margin:10px;background:#fff;color:#111}
h1{font-size:16px;margin:0 0 4px}p{font-size:13px;margin:2px 0 6px;color:#444}
button{font:inherit;font-size:13px;padding:3px 9px;margin-right:4px;border:1px solid #999;border-radius:4px;background:#f4f4f4;cursor:pointer}
canvas{display:block;width:100%;height:190px;margin-bottom:4px;cursor:grab;touch-action:none}
#read{font-size:13px;min-height:2.6em;font-variant-numeric:tabular-nums}
.k{display:inline-block;width:14px;height:3px;vertical-align:middle;margin:0 4px 0 12px}
</style></head><body>
<h1 id="title"></h1>
<p>Scroll to zoom, drag to pan, double-click to reset. Move the pointer over a chart to read the values.</p>
<div><button data-s="600">10 min</button><button data-s="3600">1 h</button><button data-s="21600">6 h</button><button data-s="0">All</button><span id="legend"></span></div>
<div id="read"></div><div id="charts"></div>
<script>
const D=__DATA__;
const COL=["#1f6feb","#d1242f","#1a7f37","#9a6700","#8250df","#0a7a7a","#bc4c00","#6e7781","#cf222e","#116329"], NC=COL.length, OFF=D.offset_h*3600, PADL=62, PADR=10, PADT=20, PADB=22;
const tAll0=Math.min(...D.logs.map(l=>l.t0)), tAll1=Math.max(...D.logs.map(l=>l.t0+(l.n-1)*D.step));
let x0=tAll0, x1=tAll1, hover=null;
document.getElementById("title").textContent="Bring-up logs: "+D.logs.map(l=>l.name).join(", ")+" (times "+D.tz+", "+D.step+" s averages)";
document.getElementById("legend").innerHTML=D.logs.map((l,i)=>`<span class="k" style="background:${COL[i%NC]}"></span>${l.name}`).join("");
const charts=D.cols.map((c,ci)=>{const cv=document.createElement("canvas");document.getElementById("charts").appendChild(cv);return {cv,ci,title:c}});
const pad=n=>String(n).padStart(2,"0");
function fmt(t,sec){const d=new Date((t+OFF)*1000);return pad(d.getUTCMonth()+1)+"-"+pad(d.getUTCDate())+" "+pad(d.getUTCHours())+":"+pad(d.getUTCMinutes())+(sec?":"+pad(d.getUTCSeconds()):"")}
function idx(l,t){return Math.max(0,Math.min(l.n-1,Math.round((t-l.t0)/D.step)))}
function niceStep(span,n){const raw=span/n,p=Math.pow(10,Math.floor(Math.log10(raw)));for(const m of[1,2,5,10])if(raw<=m*p)return m*p;return 10*p}
function draw(){
  for(const ch of charts){
    const cv=ch.cv,dpr=window.devicePixelRatio||1,W=cv.clientWidth,H=cv.clientHeight;
    cv.width=W*dpr;cv.height=H*dpr;const g=cv.getContext("2d");g.scale(dpr,dpr);g.clearRect(0,0,W,H);
    const pw=W-PADL-PADR,ph=H-PADT-PADB;let lo=Infinity,hi=-Infinity;
    for(const l of D.logs){const v=l.v[ch.ci];for(let i=idx(l,x0);i<=idx(l,x1);i++){const y=v[i];if(y===null)continue;if(y<lo)lo=y;if(y>hi)hi=y}}
    if(!isFinite(lo)){lo=0;hi=1}if(hi-lo<0.2){const m=(hi+lo)/2;lo=m-0.1;hi=m+0.1}const m=(hi-lo)*0.08;lo-=m;hi+=m;
    const X=t=>PADL+(t-x0)/(x1-x0)*pw,Y=y=>PADT+(hi-y)/(hi-lo)*ph;
    g.font="12px system-ui,sans-serif";g.fillStyle="#111";g.fillText(ch.title,PADL,13);
    g.strokeStyle="#e3e3e3";g.fillStyle="#555";g.lineWidth=1;
    const ys=niceStep(hi-lo,4);g.textAlign="right";
    for(let y=Math.ceil(lo/ys)*ys;y<=hi;y+=ys){g.beginPath();g.moveTo(PADL,Y(y));g.lineTo(W-PADR,Y(y));g.stroke();g.fillText(+y.toFixed(2),PADL-6,Y(y)+4)}
    const steps=[10,30,60,300,600,1800,3600,7200,10800,21600,43200,86400];const ts=steps.find(s=>(x1-x0)/s<=Math.max(2,pw/110))||86400;
    g.textAlign="center";
    for(let t=Math.ceil((x0+OFF)/ts)*ts-OFF;t<=x1;t+=ts){g.beginPath();g.moveTo(X(t),PADT);g.lineTo(X(t),PADT+ph);g.stroke();g.fillText(fmt(t,ts<60),X(t),H-6)}
    g.textAlign="left";g.strokeStyle="#999";g.strokeRect(PADL,PADT,pw,ph);
    g.save();g.beginPath();g.rect(PADL,PADT,pw,ph);g.clip();
    D.logs.forEach((l,li)=>{const v=l.v[ch.ci],a=idx(l,x0),b=idx(l,x1),per=Math.max(1,Math.floor((b-a)/(pw*2)));
      g.strokeStyle=COL[li%NC];g.lineWidth=1.3;g.beginPath();let first=true;
      for(let i=a;i<=b;i+=per){let mn=v[i],mx=v[i];if(mn===null){first=true;continue}for(let j=i+1;j<i+per&&j<=b;j++){if(v[j]===null)continue;if(v[j]<mn)mn=v[j];if(v[j]>mx)mx=v[j]}
        const x=X(l.t0+i*D.step);if(first){g.moveTo(x,Y(mn));first=false}else g.lineTo(x,Y(mn));if(mx!==mn)g.lineTo(x,Y(mx))}
      g.stroke()});
    if(hover!==null){g.strokeStyle="#111";g.lineWidth=1;g.setLineDash([4,3]);g.beginPath();g.moveTo(X(hover),PADT);g.lineTo(X(hover),PADT+ph);g.stroke();g.setLineDash([])}
    g.restore();
  }
  const r=document.getElementById("read");
  if(hover===null){r.textContent="Showing "+fmt(x0)+" to "+fmt(x1)}
  else r.innerHTML="<b>"+fmt(hover,true)+"</b> &nbsp; "+D.logs.map((l,li)=>{const t=l.t0+idx(l,hover)*D.step;if(Math.abs(t-hover)>D.step*2)return "";
    const i=idx(l,hover);return `<span class="k" style="background:${COL[li%NC]}"></span>${l.name}: `+[[0," °C"],[1," %RH"],[2," hPa"],[3," VOC"]].filter(([c])=>l.v[c][i]!==null).map(([c,u])=>l.v[c][i]+u).join(", ")}).join("");
}
function clamp(){const span=Math.min(x1-x0,tAll1-tAll0);if(x0<tAll0){x0=tAll0;x1=x0+span}if(x1>tAll1){x1=tAll1;x0=x1-span}}
function tAt(cv,e){const r=cv.getBoundingClientRect();return x0+(e.clientX-r.left-PADL)/(r.width-PADL-PADR)*(x1-x0)}
for(const ch of charts){const cv=ch.cv;let drag=null;
  cv.addEventListener("wheel",e=>{e.preventDefault();const t=tAt(cv,e),f=e.deltaY<0?0.8:1.25,span=Math.max(60,Math.min(tAll1-tAll0,(x1-x0)*f)),k=(t-x0)/(x1-x0);x0=t-k*span;x1=x0+span;clamp();draw()},{passive:false});
  cv.addEventListener("pointerdown",e=>{drag={x:e.clientX,x0,x1};cv.setPointerCapture(e.pointerId);cv.style.cursor="grabbing"});
  cv.addEventListener("pointermove",e=>{if(drag){const r=cv.getBoundingClientRect(),dt=(e.clientX-drag.x)/(r.width-PADL-PADR)*(drag.x1-drag.x0);x0=drag.x0-dt;x1=drag.x1-dt;clamp()}hover=tAt(cv,e);if(hover<x0||hover>x1)hover=null;draw()});
  cv.addEventListener("pointerup",()=>{drag=null;cv.style.cursor="grab"});
  cv.addEventListener("pointerleave",()=>{if(!drag){hover=null;draw()}});
  cv.addEventListener("dblclick",()=>{x0=tAll0;x1=tAll1;draw()});
}
for(const b of document.querySelectorAll("button"))b.onclick=()=>{const s=+b.dataset.s;if(!s){x0=tAll0;x1=tAll1}else{const mid=hover??(x0+x1)/2;x0=mid-s/2;x1=mid+s/2;clamp()}draw()};
addEventListener("resize",draw);draw();
</script></body></html>
"""


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def read(path, names):
    """-> (first bucket's epoch seconds, bucket count, [values per chart]) for the log's columns `names`
    (one per chart, None where the sensor has no such reading). Gaps carry the last value; a column the
    log never filled stays None."""
    buckets = {}
    for row in csv.DictReader(open(path, encoding="utf-8", newline="")):
        try:
            t = datetime.fromisoformat(row["time"]).replace(tzinfo=timezone.utc)
        except (ValueError, KeyError, TypeError):
            continue
        b = buckets.setdefault(int(t.timestamp()) // STEP_S, [[0.0] * len(names), [0] * len(names)])
        for i, c in enumerate(names):
            v = num(row.get(c)) if c else None
            if v is not None:
                b[0][i] += v
                b[1][i] += 1
    k0, k1 = min(buckets), max(buckets)
    cols, last = [[] for _ in names], [None] * len(names)
    for k in range(k0, k1 + 1):
        if k in buckets:
            s, n = buckets[k]
            last = [round(s[i] / n[i], 2) if n[i] else last[i] for i in range(len(names))]
        for i, v in enumerate(last):
            cols[i].append(v)
    return k0 * STEP_S, k1 - k0 + 1, cols


def main():
    out, logs = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
    data = {"step": STEP_S, "offset_h": UTC_OFFSET_H, "tz": TZ_NAME, "cols": [t for _, t in COLS], "logs": []}
    for log in logs:
        name = log.stem.replace("bringup_", "")
        header = open(log, encoding="utf-8").readline().strip().split(",")
        if "sht40_t_c" in header:     # rev C: one line per sensor
            for sensor, names in SENSORS_C:
                t0, n, cols = read(log, names)
                data["logs"].append({"name": f"{name} {sensor}", "t0": t0, "n": n, "v": cols})
        else:
            t0, n, cols = read(log, [c for c, _ in COLS])
            data["logs"].append({"name": name, "t0": t0, "n": n, "v": cols})
    out.write_text(PAGE.replace("__DATA__", json.dumps(data, separators=(",", ":"))), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} kB) from {len(logs)} log(s)")


if __name__ == "__main__":
    main()
