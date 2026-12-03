"""Mark up the assembly instruction with its open redlines: python redlines.py

Writes <PN>_assembly_instructions_rev_<X>_redlines.html beside this script (a preview, not a record):
the issued instruction, with each open redline struck through in red where its old text is, the new text
underlined in red, and a comment in the right margin (ID, why, who raised it and in which build).
Redlines that change something outside the instruction (a BOM line, the software README) are listed at the
end with the same markup.

redlines.csv is the running list of changes found while building, not yet in the build document:
  id, raised, build, where, was, now, reason, raised_by, status, incorporated_in
`was` is the text exactly as it appears in the document; for an addition, quote the sentence it follows and
repeat it at the start of `now`. The build document is not regenerated for each redline. When a build is
finished, the open redlines are made in the sources (steps.json, bom.csv, ...) in one pull request, the
documents are regenerated once, and each row becomes `incorporated` with that pull request.
"""
import csv
import difflib
import html
import re
from pathlib import Path

import build_document as bd

HERE = Path(__file__).resolve().parent
FIELDS = ["id", "raised", "build", "where", "was", "now", "reason", "raised_by", "status", "incorporated_in"]

CSS = """
.rlwrap{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:24px;max-width:1240px;margin:0 auto;padding:0 16px}
.rlwrap>main{max-width:none;margin:0}
aside.rl{position:relative;border-left:2px solid #f2c4c4}
.cm{position:absolute;left:10px;right:0;background:#fff6f6;border:1px solid #e6a3a3;border-radius:6px;padding:6px 8px;font-size:12px;line-height:1.35}
.cm b{color:#b00}.cm .by{color:#555;margin-top:3px}
del.rl{color:#c00;text-decoration:line-through}ins.rl{color:#c00;text-decoration:underline;text-decoration-thickness:2px}
sup.rlm{color:#fff;background:#c00;border-radius:3px;padding:0 3px;font-size:10px;margin-left:2px}
.rlbanner{max-width:1240px;margin:12px auto;padding:8px 16px;border:2px solid #c00;color:#b00;font-weight:600}
.rlother td,.rlother th{border:1px solid #ccc;padding:5px 7px;vertical-align:top;font-size:13px}.rlother{border-collapse:collapse;width:100%}
.hl{background:#ffe9e9}
@media (max-width:900px){.rlwrap{grid-template-columns:1fr}aside.rl{border-left:0}.cm{position:static;margin:6px 0}}
@media print{.rlwrap{grid-template-columns:minmax(0,1fr) 220px}}
"""

JS = """
function place(){
  if (matchMedia('(max-width:900px)').matches) return;
  const aside=document.querySelector('aside.rl'), top=aside.getBoundingClientRect().top+scrollY; let y=0;
  for (const c of document.querySelectorAll('.cm')){
    const m=document.getElementById('m-'+c.dataset.id);
    let t=m? m.getBoundingClientRect().top+scrollY-top : y; t=Math.max(t,y);
    c.style.top=t+'px'; y=t+c.offsetHeight+8;
  }
  aside.style.minHeight=y+'px';
}
addEventListener('load',place); addEventListener('resize',place);
for (const c of document.querySelectorAll('.cm')){
  const m=()=>document.getElementById('m-'+c.dataset.id);
  c.onmouseenter=()=>m()&&m().classList.add('hl'); c.onmouseleave=()=>m()&&m().classList.remove('hl');
}
"""


def redline(was, now):
    """Word-level redline of was -> now: deleted words in red strike-through, added words red-underlined."""
    a, b = re.findall(r"\S+|\s+", was), re.findall(r"\S+|\s+", now)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op in ("delete", "replace"):
            out.append(f"<del class='rl'>{html.escape(''.join(a[i1:i2]))}</del>")
        if op == "replace":
            out.append(" ")
        if op in ("insert", "replace"):
            out.append(f"<ins class='rl'>{html.escape(''.join(b[j1:j2]))}</ins>")
        if op == "equal":
            out.append(html.escape("".join(a[i1:i2])))
    return "".join(out)


def comment(r):
    return (f"<div class='cm' data-id='{html.escape(r['id'])}'><b>{html.escape(r['id'])}</b> "
            f"{html.escape(r['where'])}<div>{html.escape(r['reason'])}</div>"
            f"<div class='by'>{html.escape(r['build'])}, {html.escape(r['raised'])}: {html.escape(r['raised_by'])}</div></div>")


def main():
    rows = list(csv.DictReader(open(HERE / "redlines.csv", encoding="utf-8", newline="")))
    open_rows = [r for r in rows if r["status"] == "open"]
    doc = bd.page()
    placed, other = [], []
    for r in open_rows:
        # the page may escape quotes or not; use whichever form appears exactly once
        old = next((o for o in (html.escape(r["was"], quote=False), html.escape(r["was"]))
                    if r["was"] and doc.count(o) == 1), None)
        if old:
            doc = doc.replace(old, f"<span id='m-{r['id']}'>{redline(r['was'], r['now'])}"
                                   f"<sup class='rlm'>{html.escape(r['id'])}</sup></span>")
            placed.append(r)
        else:
            other.append(r)
    if other:
        doc += ("<h2>Redlines outside this instruction</h2><table class='rlother'><tr><th>ID</th><th>Where</th>"
                "<th>Change</th></tr>" + "".join(
                    f"<tr id='m-{r['id']}'><td>{html.escape(r['id'])}</td><td>{html.escape(r['where'])}</td>"
                    f"<td>{redline(r['was'], r['now'])}</td></tr>" for r in other) + "</table>")
    done = [r for r in rows if r["status"] != "open"]
    if done:
        doc += ("<p class='small'>Already incorporated: " + "; ".join(
            f"{html.escape(r['id'])} ({html.escape(r['where'])}, {html.escape(r['incorporated_in'])})" for r in done) + ".</p>")
    name = bd.fname(None, "assembly_instructions", "html").replace(".html", "_redlines.html")
    banner = (f"<div class='rlbanner'>MARKED-UP COPY: {len(open_rows)} open redline(s) from build(s) "
              f"{', '.join(sorted({r['build'] for r in open_rows})) or '-'}, not yet in the issued document. "
              "Red strike-through is removed, red underline is added.</div>")
    out = HERE / name
    out.write_text(
        f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{bd.data['assembly']} rev {bd.data['rev']} redlines</title><style>{bd.CSS}{CSS}</style></head><body>{banner}"
        f"<div class='rlwrap'><main>{doc}</main><aside class='rl'>{''.join(comment(r) for r in placed + other)}</aside></div>"
        f"<script>{JS}</script></body></html>", encoding="utf-8")
    print(f"wrote {out.name}: {len(placed)} redline(s) marked in place, {len(other)} outside the instruction, "
          f"{len(done)} already incorporated")


if __name__ == "__main__":
    main()
