"""Project lifecycle tracker: python tools/lifecycle.py

Writes lifecycle.html in the repo root: one page showing where the project is, for a project manager or an
auditor who does not use git. Nothing is entered here: every number and link is read from the project's own
records (plan.yaml, reviews, findings, ECRs, nonconformances, builds, purchases, the build package), so the
page is a view of the records, never a second copy. Regenerate it after any change to them.

It works on any minimalQMS product repo (the folder layout of INTERFACES.md); a record that does not exist
yet is left out. Links go to GitHub at the commit the page was generated from, so they keep pointing at the
record as it was (pass --local for links to the files on this computer instead).
"""
import csv
import datetime as dt
import html
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
E = html.escape
GATES = {"G0": "Plan and scope", "G1": "Requirements", "G2": "Design approved for build",
         "G3": "Built, tested, released", "G4": "Closed, lessons recorded"}


def sh(*a):
    try:
        return subprocess.run(a, cwd=ROOT, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        return ""


SHA = sh("git", "rev-parse", "HEAD")
REMOTE = re.sub(r"\.git$", "", sh("git", "remote", "get-url", "origin"))
LOCAL = "--local" in sys.argv or not (SHA and REMOTE.startswith("https://"))


def url(path):
    path = str(path).replace("\\", "/")
    if LOCAL:
        return path
    kind = "tree" if (ROOT / path).is_dir() else "blob"
    return f"{REMOTE}/{kind}/{SHA}/{path}"


def a(path, text=None):
    """Link to a record if it exists, plain text if not."""
    if not path or not (ROOT / str(path)).exists():
        return E(text or str(path or ""))
    return f"<a href='{E(url(path))}'>{E(text or Path(str(path)).name)}</a>"


def rows(path):
    p = ROOT / path
    if not p.exists():
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def yml(path):
    p = ROOT / path
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else None


def front(p):
    """Front matter and first heading of a Markdown record."""
    t = p.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    meta = (yaml.safe_load(m.group(1)) or {}) if m else {}
    h = re.search(r"^# (.+)$", t, re.M)
    meta["_title"] = h.group(1).strip() if h else p.stem
    meta["_text"] = t
    return meta


def is_open(status):
    s = (status or "").strip().lower()
    return not s.startswith(("closed", "incorporated", "fixed", "approved", "superseded", "rejected", "done", "accepted"))


def pill(text, kind=None):
    """Status badge. Every status maps to one of five colours, whatever its exact wording:
    done (green), open (amber), needs a decision (red), later or waiting (blue), dropped (grey)."""
    full = str(text or "").strip()
    s = full.lower()
    if s.startswith(("closed", "approved", "incorporated", "fixed", "done", "accepted", "complete", "decided", "passed", "released")):
        cls = "done"
    elif s.startswith(("superseded", "rejected", "dropped", "cancelled")):
        cls = "dropped"
    elif s.startswith(("needs", "not decided", "none")) or not s:
        cls, full = "decide", full or "not decided"
    elif "next iteration" in s or s.startswith(("waiting", "after", "later", "not now", "deferred")):
        cls = "later"
    else:
        cls = "open"
    short = re.split(r":| \(| by ", full, maxsplit=1)[0]
    return f"<span class='pill {cls}' title='{E(full)}'>{E(short)}</span>"


LEGEND = ("<p class='legend'>" + " ".join(pill(t) for t in ("done", "open", "needs a decision", "later", "dropped")) + "</p>")


def table(head, body, cls=""):
    if not body:
        return "<p class='none'>None recorded.</p>"
    return (f"<div class='tw'><table class='{cls}'><thead><tr>" + "".join(f"<th>{E(h)}</th>" for h in head) +
            "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body) +
            "</tbody></table></div>")


def section(sid, title, inner, note=""):
    return f"<section id='{sid}'><h2>{E(title)}</h2>{f'<p class=note>{note}</p>' if note else ''}{inner}</section>"


def traveller(p):
    """(serial, passed, total, open checks) of one traveller CSV."""
    lines = list(csv.reader(open(p, encoding="utf-8", newline="")))
    serial = next((r[1] for r in lines if r and r[0] == "serial_number" and len(r) > 1), "")
    i = next((n for n, r in enumerate(lines) if r and r[0] == "stage"), None)
    checks = [r for r in lines[i + 1:] if len(r) >= 3 and r[0] and r[0] not in ("notes", "photos")] if i is not None else []
    done = [r for r in checks if r[2].strip()]
    return serial, len(done), len(checks), [f"{r[0]}: {r[1]}" for r in checks if not r[2].strip()]


def main():
    today = dt.date.today()
    plan = yml("00_planning/plan.yaml") or {}
    copier = yml(".copier-answers.yml") or {}
    name = copier.get("project_name") or (front(ROOT / "README.md")["_title"] if (ROOT / "README.md").exists() else ROOT.name)
    pn = plan.get("product", "")

    # ---- gates
    gates = plan.get("gates") or []
    current = next((g["gate"] for g in gates if not g.get("actual")), None)
    steps = []
    for g in gates:
        ap = g.get("approval") or ""
        m = re.match(r"(\S+\.md)\s*\((.*?)\)(.*)$", ap)
        if g.get("actual"):
            state, label = "done", f"Passed {g['actual']}"
        elif g["gate"] == current:
            late = g.get("target") and str(g["target"]) < str(today)
            state, label = "now", f"In progress · target {g.get('target', '-')}" + (" (past)" if late else "")
        else:
            state, label = "todo", f"Target {g.get('target', '-')}"
        ev = (a(m.group(1), "approval record") + f"<div class='who'>{E(m.group(2) + m.group(3))}</div>") if m else E(ap)
        steps.append(f"<li class='{state}'><div class='dot'>{E(g['gate'])}</div><div class='gname'>{E(GATES.get(g['gate'], ''))}</div>"
                     f"<div class='gstat'>{E(label)}</div><div class='gev'>{ev}</div></li>")

    # ---- records
    reviews = [front(p) | {"_dir": p.parent.relative_to(ROOT).as_posix()} for p in sorted(ROOT.glob("02_design/reviews/*/minutes.md"))]
    findings = rows("02_design/reviews/findings.csv")
    ecrs = rows("00_planning/ecrs.csv")
    ncs = [front(p) | {"_path": p.relative_to(ROOT).as_posix()} for p in sorted(ROOT.glob("nonconformance/NC-*.md"))]
    devs = [front(p) | {"_path": p.relative_to(ROOT).as_posix()} for p in sorted(ROOT.glob("deviations/*.md"))]
    redlines = rows("02_design/build_document/redlines.csv")
    risks = rows("01_requirements/risks.csv")
    reqs = yml("01_requirements/requirements.yaml") or []
    reqs = reqs if isinstance(reqs, list) else reqs.get("requirements", [])
    purchases = rows("purchasing/purchases.csv")
    open_f = [f for f in findings if is_open(f.get("status"))]
    open_nc = [n for n in ncs if is_open(str(n.get("status")))]
    open_rl = [r for r in redlines if is_open(r.get("status"))]
    open_ecr = [e for e in ecrs if is_open(e.get("status"))]
    open_risk = [r for r in risks if is_open(r.get("status"))]
    not_rcvd = [p for p in purchases if not (p.get("received_date") or "").strip()]

    # ---- builds
    builds = []
    for b in sorted(ROOT.glob("builds/*/build.yaml")):
        d = yaml.safe_load(b.read_text(encoding="utf-8")) or {}
        folder = b.parent.relative_to(ROOT).as_posix()
        units = []
        for t in sorted(b.parent.glob("traveller*.csv")):
            serial, done, total, missing = traveller(t)
            units.append((serial or "(no serial yet)", done, total, missing, t.relative_to(ROOT).as_posix()))
        builds.append((d, folder, units, sorted(p.relative_to(ROOT).as_posix() for p in b.parent.glob("*.jpg"))))
    checks_done = sum(u[1] for b in builds for u in b[2])
    checks_all = sum(u[2] for b in builds for u in b[2])

    asm = (builds[-1][0].get("assembly") or {}) if builds else {}
    state = asm.get("state") or ("released" if any(g["gate"] == "G3" and g.get("actual") for g in gates) else "in design")
    rev = asm.get("rev", "")

    # ---- needs attention
    todo = []
    for n in open_nc:
        todo.append(("Nonconformance", a(n["_path"], n.get("id", "")) + " " + E(n["_title"].split(":", 1)[-1].strip()), "needs a disposition"))
    for e in open_ecr:
        todo.append(("Change request", E(f"{e['id']} {e['title']}"), e.get("status", "")))
    for f in open_f:
        todo.append(("Review finding", a("02_design/reviews/findings.csv", f["id"]) + " " + E(f["finding"][:140] + ("…" if len(f["finding"]) > 140 else "")),
                     f.get("status") or "open"))
    for b in builds:
        for serial, done, total, missing, path in b[2]:
            if missing:
                todo.append(("Build check", a(path, serial) + f" {total - done} of {total} checks open: " + E("; ".join(m.split(":")[0] for m in missing)), "open"))
    if open_rl:
        todo.append(("Document fixes", a("02_design/build_document/redlines.csv", f"{len(open_rl)} open redlines") +
                     " to fold into the build documents: " + E(", ".join(r["id"] for r in open_rl)), "after the build"))
    if not_rcvd:
        todo.append(("Purchasing", a("purchasing/purchases.csv", f"{len(not_rcvd)} purchase lines") + " not yet received", "waiting"))

    tiles = [("Stage", current or "Closed", GATES.get(current, "All gates passed")),
             ("Design", f"{pn} rev {rev}".strip(), str(state).replace("-", " ")),
             ("Build checks", f"{checks_done} / {checks_all}" if checks_all else "–", f"{len(builds)} build(s), {sum(len(b[2]) for b in builds)} unit(s)"),
             ("Open items", str(len(open_nc) + len(open_f) + len(open_ecr)), f"{len(open_nc)} nonconformances · {len(open_f)} findings · {len(open_ecr)} change requests"),
             ("Document fixes", str(len(open_rl)), "open redlines"),
             ("Risks", f"{len(open_risk)} / {len(risks)}", "open / identified")]

    # ---- approvals register (auditor view): who, what, decision, when, evidence
    appr = []
    for g in gates:
        if g.get("actual"):
            m = re.match(r"(\S+\.md)\s*\((.*?)\)(.*)$", g.get("approval") or "")
            appr.append((str(g["actual"]), E(f"Gate {g['gate']}: {GATES.get(g['gate'], '')}"), "approved",
                         E(m.group(2)) if m else "", a(m.group(1), "minutes") if m else E(g.get("approval") or "")))
    for e in ecrs:
        if e.get("approval"):
            ev = f"<a href='{E(REMOTE)}/pull/{E(e['eco_pr'])}'>PR #{E(e['eco_pr'])}</a>" if e.get("eco_pr") and not LOCAL else a("00_planning/ecrs.csv")
            appr.append((e.get("raised", ""), E(f"{e['id']}: {e['title']}"), E(e.get("status", "")), E(e["approval"]), ev))
    for n in ncs:
        if n.get("decided_by"):
            appr.append((str(n.get("raised", "")), E(f"{n.get('id')}: disposition {n.get('disposition')}"), "decided", E(str(n["decided_by"])), a(n["_path"])))
    appr.sort(key=lambda r: r[0])

    docs = []
    for p in sorted(ROOT.glob("03_build_package/*")):
        kind = ("Bill of materials" if "A01" in p.name else "Make files (print and CAD)" if "A02" in p.name else "Test procedure" if "A03" in p.name
                else "Build traveller" if "A04" in p.name else "Incoming inspection" if "A05" in p.name else "Software" if "A06" in p.name
                else "Assembly instructions" if "assembly_instructions" in p.name else "Build document")
        docs.append((E(kind), a(p.relative_to(ROOT).as_posix())))
    src = [(E(t), a(p)) for t, p in [("Requirements", "01_requirements/requirements.yaml"), ("Risk register", "01_requirements/risks.csv"),
           ("BOM source (from the CAD)", "02_design/build_document/bom.csv"), ("Make files", "02_design/build_document/make_files"),
           ("Design notes and build-document sources", "02_design/build_document"), ("Test procedures and analyses", "02_design/test_procedures"),
           ("Software", "02_design/software"), ("Design as found (adopted design)", "02_design/as_found")] if (ROOT / p).exists()]
    recs = [(E(t), a(p)) for t, p in [("Development plan", "00_planning/plan.yaml"), ("Gate requirements", "00_planning/gates.yaml"),
            ("Roles: who may approve what", "roles.yaml"), ("Work log (session by session)", "worklog.md"), ("Change requests", "00_planning/ecrs.csv"),
            ("Review findings", "02_design/reviews/findings.csv"), ("Purchases", "purchasing/purchases.csv"), ("Nonconformances", "nonconformance"),
            ("Deviations", "deviations"), ("Time and cost scorecard", "00_planning/scorecard.csv"), ("Findings about the QMS itself", "qms/qms-findings.csv"),
            ("Project overview", "README.md")] if (ROOT / p).exists()]

    body = [
        f"<header><div class='crumb'>Project lifecycle tracker</div><h1>{E(str(name))}</h1>"
        f"<p class='goal'>{E(str(plan.get('goal', '')))}</p>"
        f"<p class='meta'>Iteration {E(str(plan.get('iteration', '-')))} · involvement: {E(str(plan.get('involvement', '-')))} · "
        f"minimalQMS revision {E(str(plan.get('qms_rev', '-')))} · generated {today} from commit "
        f"{'<a href=' + repr(REMOTE + '/commit/' + SHA) + '>' + SHA[:7] + '</a>' if not LOCAL else E(SHA[:7])}</p></header>",
        "<div class='tiles'>" + "".join(f"<div class='tile'><div class='tl'>{E(t)}</div><div class='tv'>{E(v)}</div><div class='ts'>{E(s)}</div></div>"
                                        for t, v, s in tiles) + "</div>",
        section("gates", "Where the project is", f"<ol class='gates'>{''.join(steps)}</ol>",
                "Each gate is passed by a recorded approval from a named person. A gate with no date has not been passed."),
        section("attention", "What needs attention", LEGEND + table(["Kind", "Item", "Status"], [(E(k), i, pill(s)) for k, i, s in todo])),
        section("approvals", "Approvals", table(["Date", "What was approved", "Decision", "By whom, when (as recorded)", "Evidence"],
                [(E(d), w, pill(s, "ok"), who, ev) for d, w, s, who, ev in appr]),
                "Every approval is a person's own words, quoted in the linked record."),
        section("reviews", "Design reviews", table(["Review", "Date", "Decision", "Minutes", "Review package"],
                [(E(r["_title"]), E(str(r.get("date", ""))), pill(r.get("decision", ""), "ok" if r.get("decision") == "approved" else "warn"),
                  a(r["_dir"] + "/minutes.md", "minutes"), a(r["_dir"] + "/package.md", "package")) for r in reviews])),
        section("design", "Design and build documents",
                "<h3>Build package (what a builder follows)</h3>" + table(["Document", "File"], docs) +
                "<h3>Design sources</h3>" + table(["What", "Where"], src) +
                (f"<p class='note'>CAD the current build was made from: {E(str((builds[-1][0].get('built_from') or {}).get('cad', '-')))}</p>" if builds else "")),
    ]
    for d, folder, units, photos in builds:
        inner = table(["Unit (serial number)", "Checks passed", "Still open", "Traveller"],
                      [(E(s), f"<div class='bar'><i style='width:{100 * dn // max(tt, 1)}%'></i></div>{dn} of {tt}",
                        E("; ".join(m.split(":")[0] for m in ms)) or pill("complete", "ok"), a(p, "traveller")) for s, dn, tt, ms, p in units])
        inner += (f"<p class='note'>Builder: {E(str(d.get('builder', '-')))} · started {E(str(d.get('started', '-')))} · "
                  f"{a(folder + '/build.yaml', 'build record')} · {a(folder, 'all build files')}"
                  + (" · photos: " + ", ".join(a(p, f"{n + 1}") for n, p in enumerate(photos)) if photos else "") + "</p>")
        body.append(section("build-" + str(d.get("build", "")), f"Build {d.get('build', '')}", inner))
    body += [
        section("changes", "Changes and problems",
                "<h3>Change requests</h3>" + table(["ID", "Change", "Raised", "Status"], [(E(e["id"]), E(e["title"]), E(e["raised"]),
                                                    pill(e["status"], "warn" if is_open(e["status"]) else "ok")) for e in ecrs]) +
                "<h3>Nonconformances</h3>" + table(["ID", "What", "Raised", "Status", "Disposition"],
                                                   [(a(n["_path"], str(n.get("id"))), E(n["_title"].split(":", 1)[-1].strip()), E(str(n.get("raised", ""))),
                                                     pill(n.get("status"), "warn" if is_open(str(n.get("status"))) else "ok"), pill(n.get("disposition") or "not decided")) for n in ncs]) +
                ("<h3>Deviations</h3>" + table(["Record", "What"], [(a(x["_path"]), E(x["_title"])) for x in devs]) if devs else "") +
                "<h3>Document fixes found while building (redlines)</h3>" +
                table(["ID", "Where", "Change", "Status"], [(E(r["id"]), E(r["where"]), E(r["reason"][:160]),
                                                             pill(r["status"], "warn" if is_open(r["status"]) else "ok")) for r in redlines])),
        section("reqs", "Requirements and risks",
                f"<details><summary>{len(reqs)} requirements</summary>" + table(["ID", "Requirement", "Verified by"],
                    [(E(r.get("id", "")), E(r.get("statement", "")), E(f"{r.get('verification', '')}: {r.get('verified_by', '')}")) for r in reqs]) + "</details>" +
                f"<details><summary>{len(risks)} risks ({len(open_risk)} open)</summary>" + table(["ID", "What could go wrong", "Control", "Status"],
                    [(E(r["id"]), E(r["hazard_or_failure"]), E(r["controls"]), pill(r["status"], "warn" if is_open(r["status"]) else "ok")) for r in risks]) + "</details>"),
        section("records", "All records", table(["Record", "File"], recs),
                "Everything on this page is read from these files. Their full history, with who changed what and when, is in the repository."),
    ]
    out = ROOT / "lifecycle.html"
    out.write_text("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
                   f"<title>{E(str(name))}: lifecycle</title><style>{CSS}</style></head><body><main>{''.join(body)}"
                   "<footer>Generated by tools/lifecycle.py from the project records. Not a record itself.</footer></main></body></html>",
                   encoding="utf-8")
    print(f"wrote {out.name}: stage {current}, {len(todo)} items needing attention, {checks_done}/{checks_all} build checks")


CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#16202b;--mut:#5b6876;--line:#dfe4ea;--acc:#1f6feb;--ok:#1a7f4b;--okbg:#e3f4ea;--warn:#9a5b00;--warnbg:#fdf0d5;--todo:#aab3bd;--red:#b3261e;--redbg:#fbe4e2;--bluebg:#e1ecfd}
@media (prefers-color-scheme:dark){:root{--bg:#0f141a;--card:#182029;--ink:#e6ebf0;--mut:#9aa7b4;--line:#2a343f;--acc:#6ea8ff;--ok:#5fd39a;--okbg:#143524;--warn:#f0b95a;--warnbg:#3a2c10;--todo:#56616d;--red:#ff8a80;--redbg:#40191a;--bluebg:#16294a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px 16px 48px}a{color:var(--acc)}
.crumb{color:var(--mut);font-size:12px;text-transform:uppercase;letter-spacing:.08em}h1{margin:2px 0 6px;font-size:28px}
.goal{margin:0 0 6px;max-width:75ch}.meta,.note,.who,footer{color:var(--mut);font-size:13px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:18px 0}
.tile,section{background:var(--card);border:1px solid var(--line);border-radius:10px}.tile{padding:12px 14px}
.tl{font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.06em}.tv{font-size:22px;font-weight:650;margin:2px 0}.ts{font-size:12px;color:var(--mut)}
section{padding:16px 18px;margin:14px 0}h2{font-size:18px;margin:0 0 8px}h3{font-size:14px;margin:16px 0 6px;color:var(--mut)}
.gates{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;padding:0;margin:8px 0 0}
.gates li{border:1px solid var(--line);border-radius:8px;padding:10px;border-top:4px solid var(--todo)}
.gates li.done{border-top-color:var(--ok)}.gates li.now{border-top-color:var(--acc);box-shadow:0 0 0 2px color-mix(in srgb,var(--acc) 25%,transparent)}
.dot{font-weight:700}.gname{font-weight:600}.gstat{font-size:13px;margin:4px 0}.gev{font-size:13px}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}th{text-align:left;font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.05em}
th,td{padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}tr:last-child td{border-bottom:0}
.pill{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;white-space:nowrap}.pill.done{background:var(--okbg);color:var(--ok)}.pill.open{background:var(--warnbg);color:var(--warn)}
.pill.decide{background:var(--redbg);color:var(--red)}.pill.later{background:var(--bluebg);color:var(--acc)}.pill.dropped{background:var(--line);color:var(--mut)}
.legend{margin:0 0 8px;font-size:12px}
.bar{height:6px;background:var(--line);border-radius:3px;margin-bottom:3px;min-width:90px}.bar i{display:block;height:6px;background:var(--ok);border-radius:3px}
details{margin:8px 0}summary{cursor:pointer;font-weight:600}.none{color:var(--mut);margin:4px 0}footer{margin-top:20px}
@media print{body{background:#fff}section,.tile{break-inside:avoid}details{display:block}}
"""

if __name__ == "__main__":
    main()
