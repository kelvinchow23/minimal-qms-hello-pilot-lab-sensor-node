"""Show the build document's redlines: python redlines.py  ->  redlines.html (a preview, not a record).

redlines.csv is the running list of changes found while building, marked up but not yet in the build
document. Each row says where (a step, check, BOM line or file), what it says now (`was`), what it should
say (`now`), why, and which build found it. The page shows each change as a redline: deleted text struck
through in red, added text underlined in red.

The build document is not regenerated for each redline. When a build is finished, the open redlines are
made in the sources (steps.json, bom.csv, ...) in one pull request, the documents are regenerated once,
and each row's status becomes `incorporated` with that pull request in `incorporated_in`.
"""
import csv
import difflib
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ["id", "raised", "build", "where", "was", "now", "reason", "raised_by", "status", "incorporated_in"]
CSS = """body{font:14px/1.45 system-ui,'Segoe UI',sans-serif;margin:24px auto;max-width:1100px;color:#111;background:#fff}
h1{font-size:20px}table{border-collapse:collapse;width:100%}th,td{border:1px solid #ccc;padding:6px 8px;vertical-align:top;text-align:left}
th{background:#f3f3f3;font-size:12px}del{color:#c00;text-decoration:line-through}ins{color:#c00;text-decoration:underline;text-decoration-thickness:2px}
.st{white-space:nowrap}.done{color:#777}td.chg{width:45%}td.why{width:25%}td.fd{width:16%;font-size:12px}"""


def redline(was, now):
    """Word-level redline of was -> now: deleted words in <del>, added words in <ins>."""
    a, b = re.findall(r"\S+|\s+", was), re.findall(r"\S+|\s+", now)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op in ("delete", "replace"):
            out.append(f"<del>{html.escape(''.join(a[i1:i2]))}</del>")
        if op == "replace":
            out.append(" ")
        if op in ("insert", "replace"):
            out.append(f"<ins>{html.escape(''.join(b[j1:j2]))}</ins>")
        if op == "equal":
            out.append(html.escape("".join(a[i1:i2])))
    return "".join(out)


def main():
    rows = list(csv.DictReader(open(HERE / "redlines.csv", encoding="utf-8", newline="")))
    open_n = sum(r["status"] == "open" for r in rows)
    body = [f"<h1>Redlines: LSN-A-0001 build document</h1><p>{open_n} open, {len(rows) - open_n} incorporated. "
            "Red strike-through is removed, red underline is added.</p><table><tr><th>ID</th><th>Where</th>"
            "<th>Change</th><th>Why</th><th>Found</th><th>Status</th></tr>"]
    for r in rows:
        cls = "" if r["status"] == "open" else " class='done'"
        status = r["status"] + (f"<br>{html.escape(r['incorporated_in'])}" if r["incorporated_in"] not in ("", "-") else "")
        body.append(f"<tr{cls}><td class='st'>{html.escape(r['id'])}</td><td>{html.escape(r['where'])}</td>"
                    f"<td class='chg'>{redline(r['was'], r['now'])}</td><td class='why'>{html.escape(r['reason'])}</td>"
                    f"<td class='fd'>{html.escape(r['build'])}<br>{html.escape(r['raised'])}<br>{html.escape(r['raised_by'])}</td>"
                    f"<td class='st'>{status}</td></tr>")
    body.append("</table>")
    out = HERE / "redlines.html"
    out.write_text(f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Redlines LSN-A-0001</title>"
                   f"<style>{CSS}</style></head><body>{''.join(body)}</body></html>", encoding="utf-8")
    print(f"wrote {out.name}: {open_n} open of {len(rows)}")


if __name__ == "__main__":
    main()
