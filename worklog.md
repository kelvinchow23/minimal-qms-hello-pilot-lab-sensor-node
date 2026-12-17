# Work log

Check-ins and notable working decisions (SOP-003 §7). Newest at the top. Not approvals.

## 2026-12-14 (tracker published from work branches; minimalQMS cleanup list): agent (Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "It has more value during branches rather than main. If it's just in main, it's only in released state ever; that makes zero sense. The point is to assist it during the lifecycle."
- **Done, in this repo, the photoreactor and the plate resort:** the tracker is published from `main` and every active branch (`tools/tracker_site.py`); the front page is the branch that changed last. The link is the first line of the README. Pages turned on for the photoreactor and the plate resort, and every branch may deploy in all three.
- **Next:** port it to the rulebook product template. kc is collecting a minimalQMS cleanup list for after G2 (findings volume, audit rounds, the tracker as the gate-review source document).
- **Time (qms, not product):** agent about 45 min; kc about 10 min.

## 2026-12-13 to 2026-12-14 (sensor board re-routed with Freerouting, pre-fab audit, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "Ok, we should be free routing and redoing this board and running an independent
  review afterwards. No reason why you should be doing this yourself. We have it installed; please install it in
  this environment if needed. Do this again. Go and ensure it's following the latest KiCad skills with updated
  JLCPCB requirements." Then: "I think the skill is to draw out the main component lines that are sensitive before
  letting it freely autoroute; is it true for this skill?", "Yes, do it the skill's way", "but you can compare it
  with the best option so far". On the result: "Do it on s3, but look at this trace; it doesn't look good. Is it
  substantially better than r4? I see no real difference. What does more vias mean; is that good?"
- **Done (LSN-A-0002 rev A, board only):** Freerouting 2.6.0 and Java 25 installed under C:\Users\kthch\tools.
  Placement rounds r0 to r5 (r4 won: C7, R19, F1, U7 moved); Freerouting alone (r6 to r11) could not route round
  the BMP581's single mask opening cleanly. Final (s3), the skill's way: power, ground and the BMP581/SHT40 bus exits
  drawn and locked, Freerouting for the rest, then tidied (SDA's loop round U7 and J2 replaced by one straight
  bottom track, Freerouting's ground tracks under the bottom pour removed). C5, C6, C8 turned 180°. Details and the
  comparison with r4 in design_notes.md; scripts and every attempt in `routing/`.
- **Done (from the audit):** BMP581 pads set to Bosch's land pattern (0.325 x 0.3 mm at 0.7625 mm; were 0.375 mm
  long); the 0.12 mm exception at U4 removed; ground pours kept 0.5 mm from the board edge. DRC 0 errors,
  0 unconnected, parity clean; ERC 0; routing audit no flags; mask check 0. Gerbers, drill, zip, CPL, reports and
  render re-exported. Parts and the BOM unchanged.
- **Independent audit:** a fresh agent session audited the board (`fab/LSN-A-0002_rev_A/LSN-A-0002_prefab_audit_rev_A.md`):
  all tiers pass except one high item, the part orientation check at the order (ECR6-53); low items fixed as above,
  or already decided (INT on GND, ECR6-45), or raised (no board washing, ECR6-54). DR-005 decision 2 and 5 updated.
- **Answered kc:** s3 is better where it matters for this board: no bare track inside the BMP581's opening (r4 had
  five, a solder-bridge risk) and power drawn on purpose; the shorter +3V3 is tidier but changes nothing electrically
  at these currents. More vias are not better in themselves; here they are ground drops on the tongue and stitching.
- **Not done:** the JLCPCB cart still has the older upload (item Y22): re-upload needs kc's OK; the Fusion board model
  still has C7, R19, F1, U7 at their old places; the DR-005 review copy (Claude Docs) not updated to the new decision 2.
- **Next:** kc's OK to re-upload to the cart; then kc's answer to DR-005.
- **2026-12-14, kc on the cart (quoted, proofread):** "Yes, re-upload", then "Re-upload and have a way to check
  component placing". Re-upload replaces cart item Y22; nothing is ordered or paid.
- **Done (cart):** new Gerbers, BOM and CPL uploaded as item Y42 with Y22's settings (Standard PCBA, top, 5, ENIG,
  tented, serial number "Number only" at the 10 x 2 mm box, Temperature Sensor HS 902590), Board Cleaning No
  (ECR6-54), U4 selected by hand again; 142.98 USD (PCB 21.20, assembly 121.78). Y22 deleted; the five photoreactor
  items untouched. Nothing ordered or paid.
- **Done (placement check, kc's ask):** `fab/LSN-A-0002_rev_A/LSN-A-0002_placement_check_rev_A.png` (made by
  `routing/placement_dump.py` and `placement_check.py`): the board from above, pin 1 of every polarized part in red,
  with what to look for on JLCPCB's model; also in the make files (A02). JLCPCB's preview checked against it: U2,
  U5, U7, J2 right; U4 shows its pin-1 dot at our pin 1 but a triangle at the opposite corner, as on 2026-12-10;
  D1's model marking not readable. Recorded in `jlc_rotations.csv`. "Confirm Parts Placement" Yes with "Do not
  confirm automatically" ticked, so JLCPCB's placement waits for our approval instead of going ahead after 72 h.
  BOM line A3, A02 README and DR-005 cost line updated to the new quote.
- **Time:** agent about 4 h (design); human about 0.3 h (design). My reading of the split.
- **2026-12-14, kc before approving (quoted, proofread):** "Ok, so we're good here? I'll double check one more
  time, but in the meantime, are we good to approve? Give me the approval docs so I can review one more time."
- **Done (review copy and package):** DR-005 package and its review copy (Claude Docs) brought to the re-routed
  board: decision 2 rewritten (Freerouting the skill's way, the pre-fab audit); ECR6-7, ECR6-51, ECR6-6 and ECR6-52
  marked done; ECR6-53 added to decision 5 and ECR6-54 to the done list; board price 41.10 CAD. ECR6-54 done now
  instead of as a redline: step 4 asks for no-clean solder wire and says not to wash or wipe the board; build
  package rebuilt. DR-005 also says the Fusion board model is brought to the new placement before release.
- **2026-12-14, kc on the JLCPCB cart (quoted, proofread):** "The naming convention on JLCPCB boards is
  inconsistent. I would like it to name the LSN-A-#### number; this is true for all ones, even the PHR project.
  Consistency is important. If you want, you can name the non-assembly number too for the bare boards, and the
  assembly one have the -A- number. Do it for all items in the cart."
- **Done (cart):** JLCPCB's "Customer #" field set to the assembly part number on every cart item: Y42 LSN-A-0002,
  Y41 PHR-A-0002, Y40 PHR-A-0004, Y37 PHR-A-0003, Y36 PHR-A-0005, Y32 PHR-A-0001. Read back after a reload. JLCPCB
  keeps one Customer # per item (board and assembly share it), so the bare-board numbers could not go in as well.
  The item titles are the uploaded file names and cannot be edited in the cart; they still mix bare and assembly
  numbers. Nothing else in the cart changed; nothing ordered or paid.
- **Time:** agent about 0.6 h (review 0.4, purchasing 0.2); human about 0.1 h (review). My reading of the split.
- **kc (quoted, proofread):** "Figure out how to rename it; it's going to get confusing if not."
- **Done (cart):** every item renamed `<assembly PN>_<board PN>_<short name>_rev_A`, with Customer # set again to the
  assembly PN. The LSN board was uploaded again from the same files under the new name (Y43, 142.98 USD, every
  setting as Y42, U4 selected by hand) and Y42 deleted. The five photoreactor items were renamed through JLCPCB's
  Edit Order (BOM, part choices and placement kept; each gets a new Y number): Y36 to Y44 PHR-A-0005 deep-UV LED,
  Y41 to Y45 PHR-A-0002 hub, Y40 to Y46 PHR-A-0004 blue LED (baking kept), Y37 to Y47 PHR-A-0003 green LED, Y32 to
  Y48 PHR-A-0001 controller. Prices unchanged except the controller's assembly line, 142.08 to 142.09 USD (part
  pricing). Product description on the photoreactor items: DIY, HS 902300, as before. Nothing ordered or paid. The
  photoreactor repo does not record this; it is only here.
- **Done (records):** Y42 to Y43 in the design notes, the BOM's A3 note and the make-files README; package rebuilt.
- **Proposed (playbook):** the naming rule and the rename steps in the KiCad private add-on, playbook-private PR #32,
  not merged.
- **kc (quoted, proofread), 2026-12-14:** "Merge it" (playbook-private PR #32).
- **Done (playbook):** playbook-private PR #32 merged (d9250e2): JLCPCB cart items named by part number.
- **kc (quoted), 2026-12-14, about 02:25 EST:** "Approve", to "Do you approve ECR-006 for build with the DR-005
  decisions as proposed?"
- **Done (approval record):** `02_design/reviews/DR-005/minutes.md`; ECR-006 `approved`; DEV-004 approved; the 33
  findings, 7 risks and FI-001 and FI-007 set as the five decisions propose (closed, accepted, or `later:` with what
  closes them); build package title block Approved for build, rebuilt; plan.yaml next, README status. The tracker
  now carries risks marked `later:` with the other carried items instead of listing them as decisions (tools/lifecycle.py,
  one line; the same fix belongs in the template, with the earlier tracker card). kc's three review-copy comments of
  2026-12-13 were already answered; the heat one is quoted in the minutes under decision 3.
- **Not done:** Fusion milestones for rev C (LSN-A-0001 v55, LSN-0001 v10, LSN-0002 v9, LSN-A-0002 v12): Fusion has the
  plate resort assembly open and 2.3 GB RAM free, and milestones wait for kc's word. Not merged: PR #45. Not ordered:
  B002 (the JLCPCB cart and the Mouser lines), each on kc's word.
- **Done (future improvement, at the lab sensor node session's request), 2026-12-14:** FI-009 added: unit A
  (LSN-A-0001-261202A) logged nothing from 2026-12-08 16:02 to 2026-12-14 13:43 EST after one failed I2C write to the
  BME280 ended `bringup.py`, which cron starts only at boot; a reboot by kc cleared it. Suggestion: per-sensor reads,
  driver rebuild and bus recovery, a systemd service with Restart=always, a watchdog and a stale-data flag. Software,
  out of scope: noted only, not taken up in ECR-006 (kc: "this is more software ... software is out of scope of the
  project but still good to note somewhere"). No unit history file exists for B001, so none was added.
- **Time:** agent about 0.7 h (purchasing 0.5, qms 0.2); human about 0.05 h. My reading of the split.

## 2026-12-13 (DR-005 as one item, with a commentable review copy): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "So I have 46 open items; how many are actually open?" Then: "How do I review these
  cleanly? That's what you should help me decide before I am able to approve G2. This is how you should be
  thinking." And: "So to me this is only one open item, and it should list all the findings, all the proposed items,
  and an option for me to comment there whether or not I want to make any updates. And all the documents I want to
  review, I can comment to adjust before approving too. That's how it should be for organization."
- **Done (DR-005):** the package is now a decision sheet: the approval question, how to review, five decisions with a
  recommendation each, the paperwork that closes with the approval, then the reference sections. Every one of the 39
  open items sits under a decision or the paperwork, by its full ID. Decision 2's reason corrected (a routing fault
  shows up in the bring-up test, not the step 4 meter check); decision 3 quotes kc.
- **Done (review copy):** https://claude.ai/artifact/EX7EPNam9qDzhS3cEcFGWH (Claude Docs, private to kc). Decision
  tab with every item, its proposed action as a dropdown, commentable by row; one tab each for the assembly
  instructions (with the step pictures from v55), TP-002, the BOM, the traveller and the user guide.
- **Done (QMS, tools/lifecycle.py):** "Open items" shows one row per thing open on its own; what a pending review
  settles (a change request too) is folded inside that review's row, and items carried to the next build are folded
  apart. LSN now reads one open item: DR-005, with 40 inside it and 5 carried.
- **Fixed in passing:** a blank line split the service table of the rev C user guide.
- **Next:** kc's comments in the review copy, then the answer to DR-005.
- **Time:** agent about 1 h (review 0.6 h, qms 0.4 h); human about 0.1 h (review). My reading of the split.

## 2026-12-13 (tracker summary cut down; QMS): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "Link to lifecycle tracker? I still see a released mess." Then: "Yeah, when I look at
  this, which is like a summary, it's ridiculous; I didn't even look past this. It needs to be shortened a lot. Past
  findings need to be collapsed or something. The whole point of this is something lean, easy to read, and only
  focused on things some high-level person cares about to review, which is blocking. All important documents should
  be easily accessible to review before passing a gate. That's the point of this." And: "In general, there are way
  too many findings and things being raised. There's no way anyone would read this."
- **Done (QMS, tools/lifecycle.py):** the summary now shows only what waits on a person (DR-005 with its approval
  question, the review package and PR #45), the rev C documents to read before deciding, and three lines of context.
  A review package with no minutes counts as waiting for a decision (DR-005 was not shown before); risks and
  deviations it names wait on it, like findings (39 of 46 open items). Timeline and all open items folded.
- **Recorded:** QMS findings Q53 (the tracker, fixed here; to port to the rulebook template) and Q54 (too many
  findings raised: proposed rule, not decided).
- **Next:** kc's answer to DR-005; whether to port Q53 to the rulebook and to decide Q54.
- **Time:** agent about 0.5 h (qms); human about 0.1 h (qms).

## 2026-12-13 (orange housing in the instructions, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "Change the colour to orange for assembly instructions. Other than that this is good.
  Regenerate and let me look at the lifecycle tracker again." Then, asked when Fusion could be used: "Go ahead now."
  Not recorded as an approval of ECR-006: the DR-005 question is still open.
- **Done (tracker):** the ECR-006 line in `ecrs.csv` still described the first draft (LPS22HH, one cable, Qwiic SHIM,
  new housing parts); brought to the design in DR-005, with RISK-017. `plan.yaml` next points to DR-005 (e2e181a).
- **Done (CAD):** LSN-A-0001 v55: base LSN-0001 and lid LSN-0002 shown in `PETG orange F75403`, an appearance
  override in the assembly as in rev B; part designs (v10, v9) and geometry unchanged. Held first while the
  step-stool designs were open in Fusion and free RAM was 1.5 GB, until kc's go-ahead.
- **Done (package):** cover, part pictures and steps 1 to 3 and 5 to 7 rendered again from v55 (step 4, the board
  alone, stays); callouts placed again by the same rule; assembly STEP exported again from v55 (carries the orange);
  every record that cited v54 now cites v55 (BOM sources, A02 README, A04 title block and first-unit check, REQ-007
  note, README, DR-005 scope); `02_design/build_document/README.md` section on the change; package rebuilt.
- **Checks:** parts check 0 errors; every CSV, JSON and YAML record parses; each step's callout checked on its part
  in the PDF. The CAD BOM check was not run: the BOM and the components did not change, only an appearance.
- **Next:** kc's answer to the DR-005 approval question on PR #45.
- **Time:** agent about 0.75 h (documentation); human about 0.05 h (review).

## 2026-12-12 (ECR-006 review package DR-005): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "Did you generate the G2 design review yet? Is that the stage we are at? Did we already
  do G0/G1?" Then: "Yeah, we need a review package for approval and what changes were made."
- **Answered:** G0 to G4 were passed for rev A (DR-001 to DR-004, 2026-11-23 to 2026-12-04). Rev C is change
  request ECR-006, agent-driven: one approval on PR #45 before anything is ordered, in place of a G2 review.
- **Done (review):** `02_design/reviews/DR-005/package.md`: what the approval does, the approval question, scope with
  CAD versions, the changes in eight groups, cost per unit (about 103 CAD before printing; rev B 143.71), the build
  package with how far a person has checked each document (none yet), five findings with recommendations and every
  other open ECR6 finding with its proposed decision.
- **Done (records, found while preparing it):**
  - RISK-001, RISK-005, RISK-013, RISK-016 and RISK-017 controls still described the stacked design (plate, cable,
    open top, LPS22HH); rewritten for the HAT.
  - The A03 test summary of TP-002 still named the LPS22HH and 0x5C; now the BMP581 and 0x46.
  - TP-002 change history: the 2026-12-11 ID-memory line.
  - A3 sensor board price: the 2026-12-11 cart quote, 28.61 USD (41.11 CAD) a board; make-files README price line.
  - Package rebuilt; `lifecycle.py` run.
- **Checks:** parts check 0 errors; every CSV, JSON and YAML record parses.
- **Next:** kc's answer to the DR-005 approval question on PR #45; then the minutes, the order and build B002.
- **Time:** agent about 0.75 h (review); human about 0.05 h (review).

## 2026-12-11 (serial number on every sensor board, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "The part number and rev should be on the board. And if we're doing something like
  batch numbers, I wouldn't mind this either, to trace back. Is there something like this that we can trace back to
  an order?" Then: "That's fine, I missed it. Yes, we want barcoding and traceability if it's not too expensive. Add
  this to the skill."
- **Found:** "LSN-0003 rev A" is already on the board's back. JLCPCB's per-board serial ("2D barcode (Serial
  Number)") is free; its order-number marking stopped in May 2026. A 5 x 5 mm QR code fits in one place only, with
  no room for its number, so the board takes the number only.
- **Done (design):**
  - A filled 10 x 2 mm box on the bottom silkscreen under "LSN-0003 rev A" (design notes, "Change of 2026-12-11").
    Gerbers re-exported; against the 2026-12-10 set only the bottom silkscreen changed. DRC 0 unconnected, the same
    14 footprint-library warnings.
  - Traveller (A04): new fields for the sensor board serial and its JLCPCB order number (`trace_fields` in
    `steps.json`, read by `build_document.py`).
  - ID memory: TP-002 step 2, `card_preparation.md`, `bringup.py` and the service guide now write
    `LSN-A-0002 rev A <board serial> <order>`.
  - Make-files README: the Mark on PCB setting. Package rebuilt.
- **Done (purchasing):** JLCPCB cart: new item Y22 with the new Gerbers and the serial option (Number only, no
  prefix, unique number kept, from 0001, Specify Position); every other setting as Y21; U4 (C5362283) selected by
  hand again; 143.04 USD before shipping, the same as Y21. Y21 removed from the cart. The five photoreactor items
  unchanged. Nothing ordered or paid; ordering still waits on G2 (ECR-006).
- **Done (qms):** playbook PR #45 (kicad-design: leave a box, order the serial, record it) and private playbook
  PR #31 (the JLCPCB settings). Not merged.
- **Checks:** parts check 0 errors (parts library main); every CSV, JSON and YAML record parses.
- **Not checked:** D1's polarity in JLCPCB's preview (still too coarse); JLCPCB's placement check after ordering
  covers it.
- **Merge (kc, quoted):** "Merge both", answering whether to merge playbook #45 and private playbook #31.
  Both merged 2026-12-11: playbook #45 (8f9e6d7), private playbook #31 (2ab1353).
- **Time:** agent about 0.75 h (0.5 h design, 0.15 h purchasing, 0.1 h qms); human about 0.05 h (design). My reading
  of the split; correct it if wrong.

## 2026-12-11 (JLCPCB approved supplier, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "Any other certifications on their end?" Then: "OK, yeah, approved and certified. Copy
  their certs and push it, and merge to our lab private."
- **Done (purchasing):** JLCPCB added to the lab's `suppliers.csv`.
  - Approved 2026-12-11, basis `certified` on ISO 9001:2015 (CQC 00125Q36357R2M/4403, Shenzhen JLC Technology
    Group, expires 2028-09-25).
  - Also saved: IATF 16949:2016 (Intertek, to 2029-02-11) and ISO 13485:2016 (to 2029-03-24) for its Zhuhai board
    factory, ISO 14001:2015, UL E479892, the RoHS declaration and the REACH report.
  - All downloaded from https://jlcpcb.com/certifications, in `suppliers_evidence/` with a summary; not yet
    confirmed with the certification bodies.
  - Lab-private PR #8.
- **Time:** agent about 0.25 h (purchasing); human about 0.05 h (purchasing).

## 2026-12-11 (part numbers renumbered, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "Renumber LSN; it's simple." Then: "There should be a rule of an instant merge after
  updating the parts library; add it to the playbook. We should not be concerned of overloading the parts list."
  Then: "This one's different. I used to just have a shared spreadsheet where anyone would just add parts to it with
  a link to the supplier info. It's not something that needs to be well protected; it's just cross-referencing
  supplier info with an internal number to reference."
- **Found:** the LSN library branch (`parts/lsn-sensor-board`, PR #36) and the plate resort's (`parts/pst-g2`, PR #42)
  both took ECJ-0005, ECJ-0006, ECJ-0007, ECS-0001 and HWB-0037. Also, not LSN's: `parts/pst-g2` and
  `parts/photoreactor-fans` both took ECJ-0012.
- **Done (design):** LSN's parts renumbered on PR #36 (commit e3cf182) to the next free numbers across every branch:
  ECJ-0005 to ECJ-0014 (Qwiic connector J2), ECJ-0006 to ECJ-0015, ECJ-0007 to ECJ-0016, ECS-0001 to ECS-0004
  (polyfuse F1), HWB-0037 to HWB-0038. Sensor-board BOM, schematic and board PN fields, design notes and the
  schematic PDFs (fab and make files) updated; package rebuilt. ERC 0; DRC 14 footprint-library warnings, 0
  unconnected, as before. HWB-0037 is off the LSN BOM; the closed finding ECR6-8 and older worklog lines keep the old
  number as written. The JLCPCB cart files carry no PNs, so the cart item is unchanged.
- **Done (qms):** the rule, as kc put it: a new OTS part goes straight onto the library's `main`, with no PR.
  - Rulebook PR #87: SOP-002 section 5, SOP-001 section 6, AGENTS.md hard rule 1, CHANGELOG.
  - Playbook PR #43: purchasing skill, with pointers in fusion-cad, kicad-design and onshape-cad.
  - Parts-library PR #45: its AGENTS.md and README.
  - Marking a part obsolete still follows SOP-001 (recommendation in #87).
- **Next:** once #87 is merged, push the LSN parts straight to the library's `main` (PR #36's content). The
  private library's AGENTS.md needs the same line.
- **Merge (kc, 2026-12-11, quoted):** "Merge all four", answering "Merge rulebook #87, playbook #43 and
  parts-library #45 and #36?"
- **Merged** 2026-12-11: rulebook #87, playbook #43, parts-library #45, then #36 (marked ready from draft first). The
  library's check on `main`: 108 parts, 0 errors; LSN's BOM checks against it with no LSN errors.
- **Private library (kc, quoted):** "Yes, push them", answering "Push the ECJ-0008 model row and the rule line
  straight to the private library's main?" Done: private PR #13 merged (the ECJ-0008 models.csv row) and the
  AGENTS.md rule line pushed to its `main` (4840b3a). Both libraries' `main` checked together: 1 error, ECX-0002 has a
  CAD design but a blank `model` column; already there before this push, not an LSN part.
- **Time:** agent about 0.6 h (qms 0.35 h, design 0.25 h); human about 0.05 h (qms).

## 2026-12-11 (JLCPCB cart, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** on the nylon screw: "Metal is fine, actually; not ideal. Don't change anything." So
  HWB-0003 (steel) stays on the BOM. Then: "Also try to create the JLCPCB order now. I have another project with
  projects in the cart; please add on to it and save."
- **Done:** LSN-A-0002 rev A (Gerbers LSN-0003 rev A, JLC BOM and CPL rev A) quoted and saved to kc's JLCPCB cart
  as item Y21, beside the five photoreactor items, which were not touched. Settings as the make-files README:
  2 layers, 37 x 21 mm, 1.6 mm FR-4, green, ENIG, 1 oz, tented vias, Standard PCBA top side, rails by JLCPCB,
  Confirm Parts Placement Yes, quantity 5, assembly 3 to 4 days. Quote: PCB 21.20 USD, PCBA 121.84 USD, total
  143.04 USD before shipping (the 2026-12-10 quote was 142.61). All 11 BOM lines matched and in stock; U4 (BMP581,
  C5362283) came in unselected at quantity 0 and was selected by hand (JLCPCB flags it as hard to process and reviews
  it after the order). Customs description: Temperature Sensor, HS 902590. Not checked out, not paid: the order
  waits on the PR #45 (G2) approval.
- **Unsure:** the placement preview was too coarse to confirm D1's polarity; U7 and U2 pin 1 and J2's opening look
  right. JLCPCB's placement confirmation (within 72 hours of ordering) is where kc checks it.
- **Blocked:** JLCPCB is not in the lab's approved suppliers list; it is added before the first order is paid.
- **Also:** make-files README cites LSN-0001 Base v10 and LSN-0002 Lid v9 for the f3d backups; package rebuilt.
- **Time:** agent about 0.4 h (purchasing); human about 0.05 h (purchasing).

## 2026-12-11 (socket J1 to Samtec, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** relayed by the pooled-order session: "Makes sense, add the Samtec one." Then here: "I
  downloaded the Samtec model in a zip in my Downloads; please update that. Maybe a new part number? Or replace the
  existing one and remove it, since we never used the other one."
- **Checked:** Samtec SSQ-103-03-T-D (first on Mouser) has a 10.00 mm tail and would hit the lid; SSQ-103-01-T-D
  (2.64 mm tail) fits (design notes). Mouser 200-SSQ10301TD, 1.30 CAD, stock per the pooled-order session.
- **Done:** ECJ-0008 replaced in place (it was only on the unmerged parts-library branch, PR #36, and never
  bought): Samtec SSQ-103-01-T-D, Mouser, model `supplier`. Samtec STEP uploaded to `OTS library/ECJ` as
  `ECJ-0008 Socket header 2x3 Samtec` (top product renamed first; Part Number read back; v2); private models.csv
  row in parts-library-private PR #13. BOM B4, sensor-board BOM J1, design notes, step 4 check, AN-001 (J1 now rated
  -55 to 105 °C) updated; package rebuilt. Findings ECR6-37 and ECR6-42 now have their data; left for kc.
- **Found:** the plate-resort branch `parts/pst-g2` (PR #42) and this project's `parts/lsn-sensor-board` (PR #36)
  both allocate ECJ-0005 to ECJ-0007, and Fusion's `OTS library/ECJ` already holds plate-resort designs under
  ECJ-0005 to 0007. One branch must renumber before both merge. Not changed; for kc.
- **Time:** agent about 0.5 h (part_selection 0.3 h, documentation 0.2 h); human about 0.05 h.

## 2026-12-11 (pooled order needs, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), asked by the pooled-order session
- **Changed:** the lab repository's pooled order `purchasing/pooled/2026-12/needs/lsn.csv` (not committed; the
  pooled-order session holds that branch) rewritten from the rev C BOM for 5 units at full quantity, no stock netted:
  ECM-0004 5, ECX-0001 5, ECP-0001 5, ECJ-0008 5, HWN-0007 10, HWB-0003 10, HWS-0006 5. The JLCPCB board LSN-A-0002
  is left out (its own PCBA order). Every line waits on the PR #45 approval; nothing is ordered (G2 not passed).
- **Time:** agent about 0.05 h (purchasing); human none.

## 2026-12-10 (night, versions brought up to date, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc:** "Yes, update now" (to bringing the records up to the re-saved Fusion versions).
- **Done:** LSN-A-0001 v54 takes LSN-0001 Base v10, LSN-0002 Lid v9 and LSN-A-0002 Sensor board v12 (timeline
  healthy, 8 joints healthy, nothing hidden). Base and lid STL and f3d and the assembly STEP exported again from v10,
  v9 and v54. BOM, steps, make-files README, design notes, REQ-007 note and DEV-004 cite them; package rebuilt.
- **Time:** agent about 0.2 h (design 0.1 h, documentation 0.1 h); human about 0.01 h.

## 2026-12-10 (night, fusion-cad rules, ECR-006): plate-resort agent (agent, Claude Code / Claude Opus 5.5), at kc's request; recorded by design-agent
- **Changed (reported by the plate-resort session, checked in Fusion):** playbook PR #41 (merged) adds two
  fusion-cad rules: only bodies visible on save, and folders named by PN and name. Applied to LSN: the Fusion folder
  `LSN- Lab Sensor Node` renamed `LSN-A-0001 Lab sensor node`; LSN-0001 Base v10, LSN-0002 Lid v9, LSN-A-0002 Sensor
  board v12 and LSN-A-0001 v53 re-saved with sketches, construction geometry, origins and joints hidden. No
  geometry change; no references updated (v53 still takes LSN-0001 v9, LSN-0002 v8 and LSN-A-0002 v11).
- **Not yet in the records:** the BOM, make files, steps and traveller still cite v9, v8 and v52. Before the G2
  milestones, the exports must come from the latest versions (fusion-cad, releasing, step 5): update the references
  in LSN-A-0001, re-export and change the cited versions, or kc decides otherwise.
- **Still open:** LSN keeps its own `OTS parts` subfolder (older layout); the skill moves those designs to the shared
  `OTS library` folder when no build is in progress. Not touched.
- **Time:** agent about 0.1 h (qms; the plate-resort session's estimate); human none.

## 2026-12-10 (evening, later, rebuild in the original designs, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "So it should not have gone into Obsolete, the previous version. We should have just
  built off that one and continued the design history for the new base. Is it possible to continue that design
  timeline?" Then: "I'm going home shortly, but you need to put this into minimalQMS, these rules. Please do that
  first before rebuilding. We need to rebuild, absolutely."
- **Rules first:** rulebook PR #86 (SOP-002 section 4: a custom part redesigned with its assembly takes a new
  revision; decide revision or new PN with the approver before the design starts; a revision is drawn in the existing
  CAD design) and playbook PR #40 (fusion-cad Files and folders rules 5 to 7). Neither merged. Finding Q52 updated.
- **Fusion:** rev A designs moved back from `Obsolete` and renamed `LSN-0001 Base` and `LSN-0002 Lid`; the rev C
  models renamed `OBSOLETE LSN-0007 Base` and `OBSOLETE LSN-0009 Lid` and moved to `Obsolete` (never released).
  Rev B rebuilt in each original design, after rev A and its milestones: LSN-0001 Base v9 (54 timeline items, 219
  faces, 16.26 cm3) and LSN-0002 Lid v8 (32 items, 107 faces, 7.348 cm3), the same as the rev C models; sketches
  fully constrained, timeline healthy, root components now `LSN-0001 Base` and `LSN-0002 Lid`. LSN-A-0001 v52:
  components re-inserted at v9 and v8 and re-jointed (8 joints, 2 rigid groups, base grounded), timeline healthy,
  nothing hidden. Make files re-exported (STLs identical; f3d and assembly STEP new). Version numbers in the BOM,
  steps, make-files README, notes, REQ-007 note and DEV-004 updated; package rebuilt.
- **Time:** agent about 0.8 h (qms 0.3 h for the two rule PRs, design 0.4 h, documentation 0.1 h); human about
  0.05 h. The rules are minimalQMS work, under `qms`; my reading.

## 2026-12-10 (evening, design, renumbering, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "It really should just be a rev of the first sensor pod, rev B, for the housing lid and
  base." Asked "Keep LSN-0007 and LSN-0009, or make the base and lid LSN-0001 and LSN-0002 rev B with a deviation?":
  "Rev B with deviation."
- **Done:** deviation DEV-004 (open; approval asked with ECR-006). Fusion: rev A designs moved to `Obsolete` as
  `OBSOLETE LSN-0001 Base` and `OBSOLETE LSN-0002 Lid` (unchanged, milestones kept); `LSN-0007 Base` renamed
  `LSN-0001 Base`, Part Number LSN-0001, saved v11; `LSN-0009 Lid` renamed `LSN-0002 Lid`, Part Number LSN-0002,
  saved v5; LSN-A-0001 v51 takes them (timeline healthy, nothing hidden; CAD BOM matches bom.csv except B4,
  ECR6-41). Make files re-exported as `LSN-0001_base_rev_B` and `LSN-0002_lid_rev_B` (STL, f3d) and the assembly
  STEP from v51. BOM, steps and make-files README (spares from the unit's own revision), AN-001, design notes,
  REQ-007 note, service guide (spare base or lid) updated; package rebuilt. QMS finding Q52.
- **Not done:** the renamed designs keep their old root component names (`LSN-0007 Base`, `LSN-0009 Lid`), shown in
  the assembly browser and as the STEP component names; the API cannot rename a root component. For kc to look at.
- **Time:** agent about 0.6 h (design 0.4 h, documentation 0.2 h); human about 0.02 h. All product time.

## 2026-12-10 (evening, later, qms, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "If it's a PCB, the category should just be PCBA or PCB. PCBA is assembly, which is
  almost certainly all we'll buy. This is more a minimalQMS fix. Please change this and update the rule."
- **Done:** BOM categories: the HAT LSN-A-0002 is `PCBA` (was `Custom (assembly)`), its bare board LSN-0003 `PCB`
  (was `Custom (part)`); `build_document.py` takes both as custom; package rebuilt. Rule: rulebook PR #85 (SOP-002
  sections 3 and 9, CHANGELOG) and parts-library PR #43 (`lib.py`), not merged. Finding Q51. The product uses the
  categories ahead of the release that has them, at kc's request.
- **Also:** `jlc_rotations.csv` notes now describe the HAT only; `.gitignore` ignores KiCad's `.history/` (271cc4e).
- **Open with kc:** the housing base and lid as LSN-0001 and LSN-0002 rev B (kc: "It really should just be a rev of
  the first sensor pod, rev B, for the housing lid and base") against SOP-002 section 4 (new PN when not
  interchangeable); not decided.
- **Time:** agent about 0.4 h (qms 0.35 h, documentation 0.05 h); human about 0.05 h (qms). The category change is
  minimalQMS work, so it is under `qms`.

## 2026-12-10 (evening, design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "No, I don't approve yet. I had made changes to the KiCad skill, specifically the private
  skill. Had to change DRC rules for JLCPCB; please look that over and review the PCB routing again."
- **Rules read:** the private kicad-design add-on and `jlcpcb-2layer.kicad_dru` on its main (PR #27 merge): via to
  any pad 0.20 mm (tented-via mask bridge), pad to pad 0.15 mm, order with vias "Tented", silk text 1.0 mm / 0.15 mm,
  0.6/0.3 mm vias, SMT by JLCPCB and through-hole by hand (J1 already is).
- **Board:** rule file replaced by the add-on's, with the BMP581 rule kept for tracks only (ECR6-52). The routed
  board failed it with 32 errors, all vias near pads of their own net (ECR6-51). The router now keeps every via
  0.20 mm from every pad; re-routed from the same placement and tidied. DRC 0 errors, 0 unconnected, parity clean;
  47 vias, vias tented in the mask gerbers, silk text and via sizes within the rules. Fab files re-exported and
  copied into the make files; make-files README says "Tented" and step 4 (was step 5) for soldering the socket.
  Package rebuilt. Not uploaded to JLCPCB: placement, parts, BOM and CPL are unchanged, so the 142.61 USD quote
  stands; a re-upload only to check the preview is kc's call.
- **Next:** kc's decision on ECR6-51 and ECR6-52 with the open findings in PR #45, then the ECR-006 approval.
- **Time:** agent about 0.5 h (design 0.4 h, documentation 0.1 h); human about 0.02 h. All product time.

## 2026-12-10 (after midnight, review fixes, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Independent review:** the lsn-revc-review session (no design work on the HAT) wrote
  `LSN-A-0002_hat_review_rev_A.md` and findings ECR6-45 to ECR6-50 (a433a13).
- **kc (quoted):** "Yes, fix them" (to: make the recommended fixes ECR6-46 to ECR6-49, keeping INT on ground).
- **Done:** ECR6-45 kept as designed (Bosch's datasheet section 6.2: unused INT to GND, interrupt kept off; design
  note). ECR6-46: J1 pads 2 and 4 (the Pi's 5 V) have 0.5 mm clearance to the pour, DRC 0 errors, fab files
  re-exported (not re-uploaded: size, parts and quote unchanged), meter check in step 4 and the traveller. ECR6-47:
  BMP581 set-up order in `bringup.py` as Bosch's code, with read-back; tried on a simulated register map only.
  ECR6-48: AN-002 current line. ECR6-49: step 4 holds the socket on a spare male header. ECR6-50 left open (lid
  slot over the sensors, recommended for the next lid change). Package rebuilt.
- **Next:** kc's approval of ECR-006 in PR #45 (open for his decision: ECR6-36, ECR6-37/42/44, ECR6-40, ECR6-41,
  ECR6-50 and the earlier ones the PR lists).
- **Time:** agent about 0.4 h (design 0.3 h, documentation 0.1 h); human about 0.02 h. All product time.

## 2026-12-10 (after midnight, later, design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "This hand soldering is a minimal step; we should eliminate or loosen the req to allow
  for simple hand soldering. Yeah, check the height of the socket and ensure it matches the standoff length. Do one
  last independent review, yes."
- **REQ-008 reworded** as finding ECR6-35 recommended (loosened, not JLCPCB fitting J1): hand tools, at most
  hand-soldering through-hole connectors, no surface-mount soldering. ECR6-35 closed on kc's words.
- **Socket height:** Sullins drawing 10492 rev L: body 8.50 mm, tail 3.20 mm, insertion depth 6.00 mm. A seated
  socket needs an 11 mm standoff; McMaster has 10 and 12 mm only (DigiKey's bot check stopped the browser; not
  passed). Kept the 12 mm standoff and changed the steps: step 4 solders the socket flush to the board on the bench,
  step 5 fits the board to the Pi (pins 5.0 mm in, 1 mm float for tolerances). Finding ECR6-44 for kc; the socket's
  temperature rating is still not read (ECR6-42). Package rebuilt.
- **Next:** the independent review (lsn-revc-review session).
- **Time:** agent about 0.6 h (design 0.4 h, documentation 0.2 h); human about 0.05 h. All product time.

## 2026-12-10 (after midnight, design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted):** "Fusion is open" (asked to reopen Fusion so the assembly could be finished).
- **Done (assembly, Fusion):** LSN-A-0001 rebuilt for the HAT and saved as v50 (version number read back): the Pi on
  one screw and the standoff HWS-0006, the board on the standoff and the Pi's pins 1 to 6, its screw into the
  standoff, lid on. Interference checked one pair at a time (a check over the whole assembly is what closed Fusion
  before): base, lid, board, standoff and screws clear of each other; inserts in the base 7.67 mm³ each, the intended
  press fit; the Pi checked by bounding boxes, only its pins 1 to 6 inside the socket, about 5 mm in.
- **BOM from the CAD:** matches the build BOM except B4, the socket, which is modelled inside LSN-A-0002 with no
  part number of its own (finding ECR6-41, not resolved).
- **Make files and package:** STL and .f3d of the base (v10) and lid (v4), assembly STEP (v50, every PN named in it);
  board fab files copied into the make files; steps 1 to 7, cover and part pictures rendered from v50 (B4 rendered
  from the board model); build package rebuilt (rev C, draft). A02 README, BOM CAD versions and the first-unit size
  check (CAD 90.5 x 36 x 28.5 mm) updated.
- **Test records:** the pressure sensor is now the BMP581 at 0x46 in `bringup.py` (read by its registers, no
  library; finding ECR6-43), `plot_log.py`, TP-002 (lid on; step 6 over the lid's vents), the card preparation,
  AN-001 (BMP581 row, Qwiic SHIM row gone; J1's rating not yet read, finding ECR6-42) and AN-002 (BMP581, 3.3 V
  from the Pi's header).
- **Next:** kc's review of the HAT package (ECR6-35 REQ-008 is his decision); then the order, on his word.
- **Time:** agent about 1 h (0.6 h design: assembly, checks, renders; 0.4 h documentation: package, test records);
  human hands-on about 0.05 h (reopened Fusion), estimated from the chat. All product time.

## 2026-12-10 (late night, design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "It's still I2C, right? BMP581. Yeah, get off the difficult flag, that's better, and
  keep the others. I don't think the angled connector is needed. Just extend it a bit past the Pi as a HAT and we're
  good; doesn't have to be too extreme. I see how much vents there are in the housing; it's pretty much all open. Some
  mounting holes above the Pi (honestly like 1) may be enough for securing." Then: "Yeah, leave J1 off; we can buy
  this." Asked which way the tongue goes (past the SD-card end loses outside access to the card), kc chose "Past SD
  end, lose SD access".
- **Done (board):** LSN-A-0002 redrawn as a HAT, 37 x 21 mm: straight 2 x 3 socket J1 (ECJ-0008, Sullins, DigiKey) on
  the bottom over header pins 1 to 6, one M2.5 hole on a 12 mm standoff HWS-0006 at the Pi's pin-1 corner, sensor
  tongue past the SD-card end. LPS22HH replaced by the Bosch BMP581 (ECE-0015, I2C 0x46), footprint drawn from Bosch's
  datasheet. Its SDA pad sits between two GND pads, so the router script now draws the BMP581 fan-out itself before
  routing: 0 failures, DRC 0 errors, 0 unconnected, parity clean; ERC 0. J1's pads on thermal spokes (the route audit
  found pad 6 solid to the pour; it is now hand-soldered). `jlc.py` leaves out lines not bought from JLCPCB (J1).
- **Done (purchasing):** JLCPCB requote under kc's earlier upload OK: Economic PCBA refused (BMP581 Standard only);
  Standard, top side only: 142.61 USD for 5 before shipping and duties (was 201.43). BMP581 needs no rotation
  correction in the preview, but its model shows a '1' at another corner (finding ECR6-40). Stopped at Quote & Order;
  nothing saved to the cart. Parts library: ECE-0015 and ECJ-0008 on parts/lsn-sensor-board (PR #36).
- **Done (housing, Fusion):** base LSN-0007 v10 (walls 26 mm, pod past the SD-card end, divider notch for the neck,
  Pi inserts at the diagonal corners for the standoff and one screw, no board ribs or light window); lid LSN-0009 v4
  (lips, snaps, J2 opening, hole over D1); sensor board LSN-A-0002 v11 from the KiCad STEP.
- **Records:** sensor-board BOM (J1, U4, A1), build BOM (A1 to A3, B4 socket, H3 standoff, A3 at 28.52 USD), steps
  (now 7: card before the board; board on the standoff and socket; solder the socket with the Pi as its jig),
  design notes, DRU comment, findings ECR6-35 to ECR6-40, REQ-008 note.
- **Blocked:** Fusion closed during the assembly rebuild (an interference check over the full assembly, after every
  joint had passed), before the assembly was saved: LSN-A-0001 is still v49 (the upright board). Still to do once
  Fusion is open again: rebuild and save the assembly, interference check part by part, BOM from the CAD, STLs, step
  renders, build package.
- **For the next review:** ECR6-35 (REQ-008 and the builder soldering J1) is kc's decision; ECR6-37 (socket height),
  ECR6-38 (SD card, decided), ECR6-40 (quote, BMP581 marks).
- **Time:** agent about 3.5 h (2.5 h design: layout, routing, housing; 0.5 h purchasing: requote; 0.5 h
  documentation); human hands-on about 0.1 h on design (three answers), estimated from the chat. All product time
  (the two parts-library lines are this product's parts).

## 2026-12-10 (night, purchasing, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "Yes, upload it." (the 44 x 20 mm board to JLCPCB, for the preview and the quote).
- **Done:** Gerbers, BOM and CPL uploaded in Chrome; Standard PCBA, both sides, 5 boards. 12 BOM lines matched; U4
  (LPS22HH) came up unticked as "difficult" again and was ticked. Preview checked part by part against the KiCad pads:
  pin 1 of U2, U4, U5 and U7 (CPL 90) on their marks, D1's minus end on its cathode pad, J2 opening to the top edge.
  J1 (bottom) came up a quarter turn out and, once turned, one pitch off its holes: JLCPCB centres the socket's model
  on its pins, KiCad's origin is pin 1. `jlc.py` now also moves a part's CPL point (offset columns in
  `jlc_rotations.csv`); J1 at -90 degrees, moved to the centre of its pins, sits right. The new CPL was uploaded and
  checked in the preview again.
- **Quote:** 201.43 USD for 5 (PCB 21.20; Standard PCBA 180.23, of which setup 51.50 for both sides, components 81.53,
  J1 by hand with a fixture about 20.65), PCB 24 hours, assembly 4 to 5 days, before shipping and duties. Stopped at
  Quote & Order; nothing saved to the cart. BOM A3 now 40.29 USD; unit about 114 CAD before printing.
- **Findings:** ECR6-22 and ECR6-32 given the results, both recommended for closing; kc decides.
- **Time:** agent about 1 h on purchasing (upload, preview check, the J1 correction, records); human hands-on about
  0.05 h on purchasing (the OK), estimated from the chat. All product time.

## 2026-12-10 (evening, design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "Those angled sockets, how much leeway is there for soldering those? The housing seems
  real tight." Then, to the agent's proposal to open up the board guides: "Yes, open them up."
- **Agent's answer, in short:** where the socket sits along the board barely matters (the board edge rests on the
  header plastic; the long ribs and the 1.5 mm at the tip take a shift). Lean is the problem: the guides left
  0.2 mm either side, about 0.6 degrees over the board's 20 mm height, less than a right-angle socket or a factory
  header is often off.
- **Done:** base LSN-0007 v9: slots 1.91 to 2.6 mm (board_slot_w), 0.5 mm lead-in chamfers on the divider slot and the
  tip ribs, walls 0.5 mm higher (wall_h 31.1 mm; board top edge 0.96 mm below the lid). Lid LSN-0009 v3: rib gap
  2.6 mm, ribs 2.5 mm tall (still 1.54 mm over the board), lead-in chamfers. Parameters changed in the existing
  timelines; every sketch fully constrained, every feature healthy. The first save of both parts did not land (they
  were open through the assembly's references); closed, reopened directly and saved again, versions checked.
  Assembly LSN-A-0001 v49: interference only the two inserts; BOM from the CAD unchanged. Unit 94.5 x 39.6 x 33.6 mm.
  Renders, make files and build package regenerated. ECR6-30's text and tolerance (0.3 to 0.5 mm) updated.
- **Not done:** the alternate socket CJT A2541HWR-2x3P (which has a datasheet) was offered as optional; not taken up.
- **Time:** agent about 0.75 h on design; human hands-on about 0.05 to 0.1 h on design (two messages), estimated
  from the chat. All product time.

## 2026-12-10 (later, design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc (quoted, proofread):** "Yeah, is the temp sensor the one on the outside already? It's so far away from the heat
  source already. No reason it needs to extend that far out. Shorten it. And also let's make the lid a snap fit like
  previously; screws are a waste. Even two screws are good enough to secure the Pi."
- **Answer:** yes. The SHT40 (U2) is at the far tip of the tongue, low on the board, behind the slot from the heated
  SGP40 (U5); the LPS22HH (U4) is above it.
- **Done (board):** shortened to 44 x 20 mm: neck 8 to 5 mm, tongue 20.5 to 18 mm, the SGP40 and the tip sensors moved
  in with it (slot kept, 1.6 mm). Routed again by the agent's router (0 failures); one SDA via 0.37 mm from J1 pad 3
  removed by script, the track run on to the pad. DRC 0 errors, 0 unconnected, parity clean (15 expected footprint
  warnings); ERC as before. Fab files, CPL (U7 still 90), route audit and STEP regenerated; Fusion LSN-A-0002 v10.
  The route audit notes C11 (100 nF, ID memory U7) 6.7 mm from U7 and J1's GND pad solid to the pour; neither
  matters for an I2C EEPROM or a machine-soldered socket, so no finding.
- **Done (housing):** base LSN-0007 v8 rebuilt: pod 27 to 21.5 mm inside; lid bosses and their inserts gone; four snap
  grooves (r 0.6 mm, 11 mm long, 1.5 mm below the rim: two in the front wall, one in the back wall, one in the pod's
  back wall); inserts in two diagonal Pi bosses only. Lid LSN-0009 v2 rebuilt in place as a snap-on lid: a lip inside
  the walls (1.2 mm, 3 mm tall, 0.2 mm clear, a gap at the J2 opening) with four half-round bumps (r 0.5 mm, 10 mm
  long), as the rev B lid; no screw holes. Every sketch fully constrained, every feature healthy. Assembly
  LSN-A-0001 v48: the lid jointed by its outer corner to the base's, two HWB-0003 screws, two inserts; interference
  only the two inserts in their holes; BOM read from the CAD matches bom.csv (HWB-0004 off; HWN-0007 2; HWB-0003 2).
  Unit 94.5 x 39.6 x 33.1 mm. Renders, instruction (6 steps; step 5 no tool), make files and build package
  regenerated.
- **Findings:** ECR6-31 closed by kc's "Shorten it" (the unit is now 94.5 mm long). ECR6-34 raised: the snap lip is
  printed along Z, against the design-for-x snap rule; recommend accepting, as the same snap held on rev B (B001),
  with a first-unit check.
- **Next:** a JLCPCB upload for the preview and quote of the 44 x 20 mm board (needs kc's OK); kc's decisions on
  ECR6-30, 32, 33, 34; the G2 package for PR #45.
- **Time:** agent about 1.5 to 2 h on design (board, housing, assembly) and 0.25 h on documentation; human hands-on
  about 0.05 h on design (one message), estimated from the chat. All product time.

## 2026-12-10 (design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc's decisions (quoted, proofread):**
  - "Can we revisit putting a Pi Zero 2 W, or anything that has a Linux OS capability with Wi-Fi, on the same chip as
    the sensor? I would prefer this."
  - On the CM0: "33 USD still is more expensive than a Pi Zero 2 W?"
  - "So, back to my initial thought: why not just a HAT, but take consideration of heating a bit."
  - On using it without a housing: "Not hard to keep it required; just a thought." REQ-007 stays as it is.
- **Direction (the agent's reading of the above, for kc to correct):** the sensor board becomes a HAT on the Pi Zero 2 W
  with its header (ECM-0004, unchanged). A 2x20 socket on the HAT's underside; the sensors on a tongue past the Pi's
  camera end, joined by a narrow neck; the VOC sensor at the neck end, the temperature, humidity and pressure sensors
  at the tip behind a slot; no copper pour on the tongue. Housing: a Pi bay and a sensor bay, a wall at the neck,
  each vented. The Qwiic input J1, the SHIM, the cable, the plate and the board's pull-ups go; spare port J2 stays.
  Considered and not taken: the Raspberry Pi CM0 (sold only in China; AliExpress from 33 USD; hand-soldered),
  a CM4 or CM5 carrier (larger and dearer), other Linux modules (other OS), an ESP32 (not Linux).
- **Done:** socket ECJ-0006 added to the library (HanElectricity 2541FV-2x20P-B, JLCPCB C25503128, 0.14 USD).
  A full HAT was laid out and routed (2 x 20 socket, standoffs at the camera end, 85 x 30 mm).
- **kc, on the HAT layout (quoted, proofread):** "Can we go on the other side? The pins only need to be on the top 6
  or so pins, kind of like the Qwiic SHIM. We can use the other mounting holes on the opposite side. Sorry, I should
  really give you more context first. Otherwise it looks fine." Then: "Is there not like a 90 degree connector I
  can use?" and, on the agent's description of an upright board: "Yeah, redo it with this."
- **Done:** right-angle 2 x 3 socket ECJ-0007 added (Hong Cheng HC-PM254-8.5H-2x3PW-02A, JLCPCB C42163145,
  0.12 USD; no drawing, body sizes unconfirmed; CJT A2541HWR-2x3P the alternate). Board redone standing upright on
  header pins 1 to 6, beside the Pi: block over the pin-1 end, neck, sensor tongue past the SD-card end. 50 x 20 mm,
  routed, 0 unconnected, DRC 0 errors (one track moved 0.09 mm by a script after the router); fab files, board BOM
  and design notes updated. The full HAT is recorded as considered.
- **Done:** the upright layout was mirrored. Fitted in the CAD on pins 1 to 6, its tongue lay over the Pi, and J1
  was wired for the reversed pad order. Mirrored the outline and every part, rewired J1 pad n to header pin n, routed
  again: DRC 0 errors, 0 unconnected; ERC 0 (finding ECR6-32). Board STEP into Fusion (LSN-A-0002 v9).
- **kc (quoted, proofread):** "Yes, build it." (to "Build the housing as described, about 100 x 38 x 32 mm?"; the
  other choice offered was to shorten it first).
- **Done:** housing modelled as editable Fusion timelines: base LSN-0007 v7 (Pi on four insert bosses, sensor pod past
  the SD-card end, divider slot for the board's neck, tip ribs, three lid bosses, vents, port and SD openings, window
  for D1) and a new lid LSN-0009 v1 (three countersunk M2.5 screws, two ribs either side of the board's top edge, J2
  opening, vents). Assembly LSN-A-0001 v47 rebuilt: base grounded, everything else jointed, the board jointed by its
  socket to the header at pin 1; interference check clean apart from the inserts in their holes and the screw-model
  overlap; BOM read from the CAD matches bom.csv. Plate LSN-0008, SHIM ECM-0003, standoffs HWS-0006 and cable
  ECW-0001 are off the BOM. Product BOM, build document (6 steps), renders, STL, .f3d and STEP make files
  regenerated. Findings ECR6-30 (socket sizes unconfirmed), ECR6-31 (100.0 mm, at the REQ-007 limit; recommend
  shortening the pod 1 mm), ECR6-32 (the mirror) and ECR6-33 (close the stacked-housing findings) raised.
- **Next:** kc's decision on ECR6-31; a JLCPCB upload for the preview and quote of the 50 x 20 mm board (needs kc's
  OK); retire LSN-0008 in Fusion (Obsolete folder); the G2 package for PR #45.
- **Time:** agent about 4 to 5 h (design 3.5 to 4, documentation 0.5 to 1); human hands-on about 0.25 to 0.5 h on
  design (reading the layouts and answering), estimated from the chat. All product time.

## 2026-12-09 (afternoon, design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc's decisions (quoted, proofread):**
  - "Did you keep the same board footprint? Why not shrink it?" then "No, I want it smaller. This isn't always needed
    to be paired with a Pi Zero; that is our choice. Realistically it just needs the connector for the I2C to some
    other device. Any CFD study is probably going to be similar. This board, especially with less sensors, should be
    a piece of cake to redo. Anyway, please redo it with a compact size. I still want a simpler housing. How about
    using standoffs to secure the Pi, then have a plate to separate the Pi and the custom PCB, then screw in the PCB
    to the plate? That would be cleaner than two bays, and well ventilated for both sides. I don't like the complex
    design as it currently is."
  - Choices: "Sensor board on top"; "I want walls but well ventilated"; "About 35 x 20 mm"; "M2.5 nylon standoffs".
  - On the first compact layout: "The connector between the SHIM and the board should be oriented near the cutout? Is
    it just a 180 degree rotation here? And just have a notch, no need for a square cutout."
- **Sensor board LSN-A-0002 rev A:** 35 x 20 mm, two M2.5 holes 29 x 14 mm apart; laid out and routed again by the
  agent's router (0 failures). A half turn would not have put the input at the notch (the short-edge connector was J2,
  after the fuse), so J1 and J2 swapped places. DRC 0 errors, 0 unconnected, parity clean (16 expected footprint
  warnings); ERC clean; connector check no flags. Fab files re-exported (Gerbers, BOM 12 lines, CPL 18 parts; U7 still
  CPL 270). Fusion LSN-A-0002 Sensor board v7 from the new STEP.
- **Housing, new:** LSN-0007 Base (v6: vented walls in both bays, Pi bosses with M2.5 inserts, openings for the
  mini-HDMI, both micro-USB and the SD card) and LSN-0008 Plate (v2: countersunk holes for the standoffs, two board
  bosses with inserts, open cable notch at the -x end). Every sketch fully constrained. LSN-A-0001 v45: base grounded,
  everything else on joints, browser tree by kind, ghosts in BOM only; interference only intended (inserts, the SHIM on
  the pins, inside one screw model). Unit 71 x 36 x 31 mm. Make files: base and plate STL and .f3d, assembly STEP. The
  tray, body and lid drafts (LSN-0004 to LSN-0006, never released) moved to the Fusion folder Obsolete, prefixed
  OBSOLETE; their make files removed.
- **Parts library:** HWS-0006 standoff, M2.5 x 12 mm, nylon (McMaster-Carr 95783A058), on PR #36. It was first numbered
  HWS-0005, which PR #37 had taken earlier the same day for an M4 standoff; renumbered (QMS finding Q50).
- **BOM:** A1 base, A2 plate, A3 sensor board; H1 6 x HWN-0007, H2 4 x HWS-0006, H3 4 x HWB-0004, H4 2 x HWB-0003; the
  tray, body, lid and the M2 and M3 hardware are gone.
- **Findings:** ECR6-21 closed on kc's decision (board made smaller, housing replaced); ECR6-22 and ECR6-23 updated
  (the compact board needs its own quote and review); new ECR6-24 (heat with the Pi under the board: CFD not run
  again), ECR6-25 (open top), ECR6-26 (standoff model not in the CAD yet).
- **Standoffs, kc:** "Yes, download." McMaster-Carr 95783A058 simplified STEP downloaded (319 KB) and added to the
  shared Fusion OTS library as HWS-0006 M2.5x12 nylon standoff v2 (body named, Nylon 6-6 white, Part Number set);
  parts library `model` set (PR #36), models.csv and agent-models rows (private PRs). LSN-A-0001 v46: four standoffs
  jointed to the Pi holes, before the plate in the timeline; the plate jointed to the standoff tops (was a 12 mm
  offset). No new interference. The BOM read from the CAD matches bom.csv on every line (ECR6-26 closed).
- **Build document and records for the stacked housing,** kc: "Yes, update them."
  - Assembly instruction rev C rewritten: 9 steps (inserts in the base, inserts in the plate, the SHIM on the Pi, the
    Pi on the standoffs, card and cable, plate, sensor board, connect, label and power), pictures and part pictures
    rendered from LSN-A-0001 v46; the inside steps from nearly above, as the 31 mm walls hide the bosses otherwise.
  - Found in the CAD check: the standoffs stand 4.5 mm from two walls, 24 mm down, so fingers cannot turn them; a
    4.5 mm nut driver (at most 8 mm across) is in the tool list. The SD card goes in and out through the end opening
    after the Pi is in (unconfirmed: first-unit check). Buildability check added to the build-document README.
  - TP-002 setup and step 6 (open top, no lid), REQ-007 result note (71 x 36 x 31 mm), RISK-001, -005, -013, -016,
    -017 controls, AN-001 rev B (the CFD's Pi-bay rise taken for every part: sensor rows 44 degC, all within rating;
    nylon standoffs added), thermal README status (the nearest modelled case, the flip, read 5.7 degC), operating and
    service guide rev C rewritten (it still described the two-sensor board and the tray), README status line.
  - Findings: ECR6-24 now cites the 5.7 degC flip case; ECR6-27 new (100 mm cable, about 60 mm spare); ECR6-5, -9,
    -11 and -19 marked overtaken by the stacked housing, for kc to close; FI-001 and FI-007 marked as no longer
    applying, for kc to close.
  - Build package rebuilt.
- **Cheaper sources (ECR6-28),** kc: "No, it's either PiShop or McMaster; both are the same. In our BOM we will list the
  cheaper source. Same for SD cards." and "Think we can get a pack of a few SD cards off Amazon for cheap; do that while
  you are at it to get the BOM lower."
  - Checked: Digi-Key has no cheaper M2.5 x 12 male-female nylon standoff; Mouser, Amazon.ca and Memory Express could
    not be read (bot checks); PiShop sells the 4-pack at 0.95 CAD; the 380-piece kit holds only 10 of the standoffs.
  - BOM H2 now PiShop SKU 1149, McMaster 95783A058 the second source; parts library HWS-0006 notes name PiShop
    (library PR #36). Memory card ECX-0001 listed as Lexar 633x 32 GB A1 V10 at Canada Computers, 19.99 CAD, in
    place of the 64 GB SanDisk at 51.53; Amazon.ca could not be read; kc: "Keep the Lexar."
  - Unit cost now 108.80 CAD with the board estimate (rev B 143.71). Build package rebuilt.
- **JLCPCB quote of the compact board (ECR6-22),** kc: "Yes, upload; do this in Chrome." Gerbers, BOM and CPL uploaded:
  12 lines matched; U4 (LPS22HH) came up unticked as "difficult" to assemble (reviewed after the order, may cost extra) and
  was ticked; the preview's pin 1 marks are right. 157.23 USD for 5 (PCB 21.20, Standard PCBA 136.03), before shipping
  and duties; nothing saved to the cart. BOM A3 now 31.45 USD from the quote; unit about 109 CAD.
- **Board slot (ECR6-29, new):** kc asked what the notch does. It ends above the VOC sensor, so it does little to keep its
  heat from the temperature sensor; recommendation: lengthen it past U5, or remove it.
- **Blocked:** kc's decision on the board slot (ECR6-29).
- **Time (the agent's reading):** agent about 4 h design (board layout and routing twice, base, plate, assembly,
  standoffs) and 1.5 h documentation (build document, records, renders); 0.3 h qms (the part-number clash); kc about
  15 min design (the questions and the notch) and 2 min part_selection (the download OK); then agent about 0.7 h
  part_selection (standoff and card sources) and kc about 5 min part_selection.

## 2026-12-09 (design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Thermal study of rev C** (`02_design/thermal/README.md`, finding ECR6-9): a heat-flow model and Ansys Fluent CFD
  both put the stacked housing as designed about 5.4 degC above room at the SHT40, no better than rev B.
- **kc's decisions (quoted, proofread):**
  - "I don't really want foil tape, cancel that."
  - On his own ideas: "So why can't we just make the standoffs higher up by like a cm?" and "Why can't we just flip
    like I suggested before with more vents on the sensor side? You're saying radiation is already heating, who cares
    if there's some convection. Try it before you knock it." Both were run in CFD: raising the Pi 10 mm gives 2.7 degC;
    the flip gives 5.7 to 5.8 degC.
  - "Yes, raise it."
- **Designed:** LSN-0005 Body v2: Pi bosses 14 mm (were 4), body 28 mm tall (was 18); the tray pillars stay 3.5 mm;
  the SD, USB and vent openings tied to the boss height so they stay on the Pi's connectors. LSN-A-0001 v40 takes
  the body; v41 takes LSN-A-0002 v4 (the routed board; the assembly had still been on v3, though the records said v4),
  with the board's rigid group and joints made again. Unit 72 x 45 x 44 mm (REQ-007: 100 x 50 x 50).
  Interference: only intended (inserts, screws), inside supplier models, and the Pi's contact on its bosses.
- **Build package:** make files re-exported, pictures re-rendered from v41 (step 1 from a steeper view so all four
  bosses show), instruction, A01 to A06 rebuilt. BOM lines unchanged.
- **Findings raised:** ECR6-10 (the 50 mm Qwiic cable is now about the length of its run: recommend the 100 mm
  ECW-0001), ECR6-11 (14 mm free-standing Pi bosses: accept, check on the first unit).
- **CFD of the real CAD** (case `ycad`, run once 2.6 GB of RAM was free): SHT40 2.71 degC above room, as estimated.
- **Checks:** parts library `check.py`: 0 errors. CAD BOM: quantities unchanged (HWB-0037 x 3 still not modelled,
  ECR6-8). Every YAML, CSV and JSON record parses. `lifecycle.py --release-check`: 22 items block a release (19 as
  before plus ECR6-9 to ECR6-11), as expected before the build.
- **ECR6-10, kc:** "The other cable I had was pretty long; I think we're good to stick to 50." W1 stays the 50 mm
  ECW-0002; the first unit checks that it reaches J1 without strain. Then kc: "Actually, just use 100." W1 is now
  the 100 mm ECW-0001: LSN-A-0001 v42 (ghost replaced), BOM, steps 7 and 8 (the spare length is tucked under the Pi),
  the pooled needs file in lab-private. Unit parts cost 0.04 less (1.37 against 1.41).
- **Tray screws M3, kc:** "H3 is blank. Also, I don't like M2 screws. I prefer M3 and use a screw I have in inventory."
  H3 is now HWB-0009 (M3 x 20 flat head hex, in the library with a supplier model) into 3 HWN-0008 M3 inserts (new H4),
  replacing HWB-0037 (no model, ECR6-8 closed) and 3 of the HWN-0006 (now 6). LSN-0005 Body v5: tray pillars 8.4 mm,
  8.5 mm tall, holes 5.2324 x 9.5 mm (v3 had placed the holes on projected points that moved onto the Pi bosses; v4
  puts them on a construction rectangle 2*pillar_x by 2*pillar_y, v5 constrains it fully). LSN-0004 Tray v3: columns
  and head pockets 6.5 mm, holes 3.4 mm with a 6.3 mm countersink. LSN-A-0001 v43: joints made again, all fixed, no new
  interference except inside McMaster's screw model and the inserts' press fit. Steps 2 and 8, the tools (M3 insert
  tip, 2 mm hex key), part pictures H3 and H4, the service guide and the build package rebuilt. The Pi (4) and sensor
  board (2) screws stay M2, kc: "No, keep M2, I'm done making changes." The sensor board's holes are M2 (2.2 mm),
  so the Pi and the board share one screw, HWB-0036.
- **RISK-017 added** (a sensor or the sensor board fails in use; severity 2, likelihood 1, accepted), kc: "Sure, why
  not." Discussed: rev B's boards beside the Pi were easier to assemble and service, but warmer (4.5 to 6 degC measured,
  against about 2.7 degC for rev C in CFD); ease of service and assembly to be weighed against heat in a later design.
- **Independent review** (a fresh agent session, at kc's request: "Yes, run another independent review before we go
  release. I'll manually review too."): 0 critical, 2 high, 6 medium, 10 low; no wrong pin, rail or address on the
  sensor board. Report in 02_design/reviews/ECR-006_independent_review.md; findings ECR6-12 to ECR6-20, open, for kc.
- **Independent review acted on,** kc: "Yes, do both, and check the updated KiCad skill if anything needs updating
  further." (kc then asleep; agent worked on.)
  - SGP40 datasheet v1.2 downloaded from sensirion.com with kc's OK (936 KB). Fig. 14's copper matches the
    footprint exactly (ECR6-18 closed); the paste on its centre pad is now Sensirion's 1.05 x 1.5 mm stencil, and the
    HDC3020's 1.1 x 1.8 mm (TI's 85 %). Board and footprint changed; Gerbers re-exported (only the paste layer
    changed); DRC and ERC as before.
  - Order: ENIG (ECR6-13 closed) and Standard PCBA (ECR6-14, the connector's lead time is checked on the order day)
    in the board BOM, the design notes and the A02 README. The design notes now give the SHIM's AP2112K as the
    3.3 V source.
  - Steps 3 and 8 (ECR6-15, ECR6-16 closed) and a first-unit traveller check for the cable route (ECR6-19). FI-007
    (locating lip) and FI-008 (kc's point on ease of service against heat) added.
  - AN-001 and AN-002 rewritten as rev B for the rev C parts (ECR6-17 closed). The ratings were read from the makers'
    pages by a subagent on 2026-12-09; for the Sensirion, ST and Bosch PDFs, its web tool saved the PDFs in the
    session's tool-results folder and it read the text from them.
  - Updated KiCad skill (playbook main, connector and cable checks): `pcb_connector_check.py` passes (J1 and J2
    face out, nothing in the plug's path); the cable's pin order was checked by hand (the SHIM is not a KiCad board).
    The independent review is copied into the board's release folder as the pre-fab audit (Releasing 3). The board
    history line (private add-on) is added when the B002 traveller closes.
  - Still open for kc: ECR6-12 (JLCPCB placement preview: needs an upload), ECR6-20 L2 to L9, ECR6-2 to ECR6-7,
    ECR6-11.
- **JLCPCB upload and placement preview,** kc: "Yes, upload." The built-in browser cannot choose files from disk, so
  kc asked to redo it in Claude in Chrome ("Can we redo this in Claude in Chrome then? If it works, we should add this
  to our private skill."), which attached the Gerbers, BOM and CPL itself; kc signed in.
  - Settings: 2 layers, 1.6 mm FR-4, green, ENIG, 1 oz, 5 boards, no edge rounding; Standard PCBA, top side, rails by
    JLCPCB (panel 76 x 71 mm). All 16 BOM lines matched their LCSC parts; JLCPCB left the LPS22HH unticked and flagged
    it as hard to assemble (reviewed by JLCPCB, a fee may follow); ticked.
  - Placement preview, part by part: U2, U4, U5, D1, J1, J2 right; U1, U3, U7 turned -90 degrees and U6 +90 so each
    chip's pin 1 sits on the footprint's (ECR6-12 closed). The corrections are in
    02_design/sensor_board/jlc_rotations.csv, applied to the exported CPL by 02_design/sensor_board/jlc.py (now in the
    repo), and listed in the A02 README.
  - Quote: 238.68 USD for 5 boards (board 21.20, assembly with parts 217.48), before UPS shipping (about 25 USD) and
    duties: 47.74 USD a board, in the BOM (A4). Stopped at the quote: nothing saved to the cart or paid. The draft is
    saved in kc's JLCPCB account.
- **Next:** kc's yes or no on pull request #45.
- **Time (the agent's reading; the transcript was compacted, so these are estimates from the work, not timestamps):**
  agent about 6 h design (thermal model, CFD, the raise, the build package) and about 1 h qms (the simulation skill,
  playbook PRs #36 and #37); kc about 30 to 60 min design (the thermal conversation) and 5 to 10 min qms.
  JLCPCB upload, preview and quote (added after it): agent about 1 h purchasing and 0.25 h qms (private add-on PR #24,
  the Chrome upload method); kc about 10 to 15 min purchasing (the OK, the upload in the built-in browser, the sign-in).

- **Cost and redundancy, then a change of scope (kc, quoted, proofread):**
  - "That's more expensive than I was expecting. Is it just like that for these components?" The sensors were 94 %
    of the part cost.
  - "Do we really need redundancy, I'm wondering. How much cheaper is it to just make two boards for redundancy?" Two
    identical boards would not give the second make of sensor (a different way of failing) that the pairs were for.
  - "Yeah, I feel redundancy isn't needed at all. Maybe we should just change the scope: have a cheaper sensor (that
    is on par with the Qwiic level) to see how much scaling helps with price/size. That should be the scope of this
    iteration. Do the same thing but more optimized, no change in requirements."
  - "Go for a long run to fix the housing, simulation and PCB design; I'm leaving for half an hour."
- **The agent's reading, for kc to correct:** one sensor for each reading; REQ-001 and REQ-013 back to their rev B
  wording (ECR-006 had added the pairs); REQ-007, REQ-008, the stacked housing and the rest of ECR-006 stay. Sensors:
  SHT40 (U2), LPS22HH (U4), SGP40 (U5), plus the ID memory (U7). The BME280 of rev B costs 11.66 USD at JLCPCB, more
  than the SHT40 and LPS22HH together (8.08 USD), which are as accurate or better.
- **Sensor board (LSN-A-0002 rev A, not yet ordered):**
  - Schematic: one I2C bus, no multiplexer, one 4.7 kohm pull-up pair (R3, R4); sheet "Connectors, power and
    multiplexer" became "Connectors and power" (`connectors_power.kicad_sch`). ERC 0 errors, 0 warnings.
  - Board: every kept part stays where it was, so the outline, holes, J1, J2 and D1 did not move and the housing does
    not change. Routing again with the agent's router failed (one to five connections left, and one run grew past
    1.1 GB of memory and was stopped). So the routed first draft was trimmed by a script instead: the parts taken off
    went with every track and via that then led nowhere, and the channel tracks were joined into one bus where the
    multiplexer was. DRC 0 errors, 0 unconnected, parity clean (15 expected footprint warnings).
  - Fab files re-exported: Gerbers, BOM (12 lines) and CPL (18 parts). Every kept part has the same position and
    rotation in the CPL as in the checked JLCPCB preview. Route audit rewritten; the independent review is marked
    as reviewing the first draft.
- **Records:** requirements, RISK-013, -015, -016, -017, TP-002, AN-001, AN-002, bringup.py and plot_log.py, the
  thermal README, card preparation, the design notes, the BOMs, the ECR line, the plan and the README. Build package
  rebuilt. A4 is now an estimate, about 155 USD for 5 boards, 31 USD (45 CAD) a board, from JLCPCB's published
  prices; the 238.68 USD quote was for the first draft.
- **Simulation:** not run again. The CFD put heat in the Pi only, and the board's own heat (about 15 mW now) is
  within the range the heat-flow model allowed (AN-001, thermal README).
- **Housing:** no change needed. The Fusion board model (LSN-A-0002 Sensor board v4), the assembly STEP and the
  build-document pictures still show the first draft (ECR6-23); Fusion was not touched, as it is shared with another
  session.
- **Findings:** ECR6-2 closed (the HDC3020 is off the board); ECR6-21 (cost, not size: keep the housing), ECR6-22
  (upload again to JLCPCB and quote, needs kc's OK), ECR6-23 (a short independent review of the one-sensor board, then
  the Fusion model).
- **Checks:** parts library `check.py` 0 errors; every YAML, CSV and JSON record parses; `lifecycle.py --release-check`
  23 items, as expected while ECR-006 is in design.
- **Next:** kc confirms the reading above, RISK-015 (one bus, as rev B) and RISK-017 (now with no second sensor);
  then ECR6-22 and ECR6-23, then kc's yes or no on pull request #45.
- **Blocked:** a new JLCPCB upload needs kc's OK. Freerouting needs a download OK (ECR6-7).
- **Time (the agent's reading):** agent about 2.5 h design (schematic, the failed routing, the trimmed board) and
  0.5 h documentation; kc about 10 min design (the three questions), then away about 30 min.

## 2026-12-08 (design, ECR-006): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **kc's decisions in the design conversation (quoted, proofread):**
  - Size, REQ-007: "Yea, let's try to halve the one dimension and stack it, 100x50x50? Is that reasonable? We can
    always go smaller; this is just the upper bound limit. Why not just like a Pi hat?" The design is stacked with the
    sensor board in its own chamber below the controller, away from its heat, rather than a HAT on the Pi.
  - "Keep the cable": the Qwiic SHIM and one Qwiic cable to the sensor board stay.
  - Parts, option B: "Yea, swap it and let's build 0. Idk what the price breakdowns on PCB are. Any other nice features
    to have for a lab monitoring node like this you think? Before we finalize design." Temperature and humidity:
    SHT40 and HDC3020; pressure: LPS22HH and BME688; VOC: SGP40 and BME688.
  - Features and build size: "I like all 4, build 5": the status light seen with the lid on, a spare Qwiic port with
    an opening in the housing, keyhole slots to hang the unit, and an ID memory on the board; 5 units.
  - Colour: "Also this housing is orange." The tray, body and lid are shown in PETG orange, as rev B was; any colour
    is still allowed.
- **Designed (all uncommitted until this session's commit):**
  - Sensor board LSN-A-0002 rev A (bare PCB LSN-0003): schematic, layout, fab files for JLCPCB (Gerbers, BOM, CPL),
    `02_design/sensor_board/`. KiCad: DRC 0 errors, 0 unconnected, schematic parity clean, ERC 0. Routed by an
    agent-written router: Freerouting is not installed here (finding ECR6-7).
  - Housing in three printed parts: tray LSN-0004 (Fusion v2), body LSN-0005 (v1), lid LSN-0006 (v4); unit
    72 x 45 x 34 mm. Assembly LSN-A-0001 v39 in Fusion: rebuilt in v36 to v38, orange in v39. Rev B is still v34.
    CAD BOM matches the rev C BOM except the 3 HWB-0037 tray screws, which have no model (ECR6-8).
  - Build package rev C, draft, in `03_build_package/`: instruction (10 steps), A01 BOM, A02 make files (STL, .f3d,
    assembly STEP, the board's fab files), A03 test, A04 traveller, A06 software; operating and service guide rev C.
  - Requirements, risks, TP-002 and `bringup.py` for six sensors behind the multiplexer; findings ECR6-2 to ECR6-8.
  - The pooled-purchase needs file (lab-private `purchasing/pooled/2026-12/needs/lsn.csv`), every line marked as
    waiting on PR #45. Nothing ordered.
- **Cost per unit (estimate, CAD, before tax, shipping and duties):** unit parts 97.39 (51.53 of it the listed memory
  card, to be replaced by a cheaper one) and the sensor board about 66 (parts 47.26 and JLCPCB's fees, from their
  published fees, not a quote), about 163 a unit before printing. The exact board cost needs JLCPCB's quote, which
  needs the Gerbers uploaded: kc's OK first.
- **Not done:** HWB-0037 model (a McMaster-Carr download, kc's OK); the Freerouting reroute (ECR6-7); `models.csv` row
  for the ECW-0002 ghost in the private library; no plate sliced for rev C (the first build makes it).
- **Checks:** parts library `check.py`: 0 errors. CAD BOM: HWB-0037 x 3 missing (ECR6-8). Every YAML, CSV and JSON
  record parses. `lifecycle.py --release-check`: 19 items block a release (the rev C requirements not verified,
  risks open, findings ECR6-2 to ECR6-8 open), as expected before the build.
- **Next:** kc's yes or no on pull request #45 (approval for build, before anything is ordered).
- **Time (the agent's reading: product work; the stretch on the Fusion scripting quirks is still product):** agent
  about 4.5 h: 0.5 h part selection, 3 h design (board 1.75 h, housing and CAD 1.25 h), 1 h documentation; human
  hands-on 0.3 to 0.5 h on design and part selection, from the message times.

## 2026-12-08: design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **ECR-006 raised, agent-driven,** on kc's words: "Start ECR and kickoff. We want agent driven." The approval is
  one pull request, before anything is ordered (SOP-004 section 7).
- **Why, in kc's words:** "I see the parts are too expensive if we want to duplicate multiple." "I notice that in
  tandem I am more confident that these sensors I can trust more. So I want redundant sensors that do not have the
  same failure mode. I want to make a PCB with these sensors instead of relying on these Qwiic parts. This will also
  shrink the housing." "Cost and sizing is what we care about for scaling number of units." "That SD card was too
  expensive too, we can find a replacement." Cost is the reason for the change, not a requirement (kc: "cost is not a
  requirement").
- **Scope agreed in the conversation:**
  - The controller (Raspberry Pi Zero 2 W) and the Qwiic SHIM stay. kc: "I'm good with the I2C Qwiic SHIM still being
    there and routed to on board that's heat isolated from the Pi." Sourcing a controller to solder on the board was
    looked at (the CM0 module) and dropped (kc: "forget the sourcing Pi from them").
  - Stacked: the controller on top, the sensor board in its own chamber below, a floor between, each chamber vented
    (kc: "sure stack and shrink sizing"). Takes up FI-001 (lid key, new housing) and FI-002 (heat).
  - Two sensors of different makes per quantity, each logged. The agent proposed BME280 + SHT45 (temperature,
    humidity), BME280 + LPS22 (pressure), SGP40 + ENS160 (VOC), and one I2C multiplexer with each set on its own
    channel, since a second bus cannot come through the SHIM. kc on diversity: "there's only so many diverse pairs
    that can exist ... I guess it's fine for now but it can't extend for everything." Parts are chosen in the design
    of this change; none is confirmed.
  - What the redundancy covers: one sensor failing or drifting. Not the controller, card, supply, cable or
    multiplexer, and not heat that biases both sensors of a pair; a second unit beside it covers those (RISK-015).
- **Records:** ECR-006 line; REQ-001, REQ-007 and REQ-008 changed, REQ-013 extended; those and REQ-003 and REQ-015 are
  `not verified (ECR-006)`; RISK-001, -004, -005 and -013 reopened, RISK-015 and RISK-016 added; FI-001 and FI-002
  taken up; finding ECR6-1 (new top-assembly PN or rev C) for kc; plan.yaml make_buy and next.
- **ECR6-1 decided,** kc, 2026-12-08: "Rev C. PCB gets its own top level assembly which is LSN-A-0002, with the PCB itself being a part (that we never get because they should all come assembled)." The unit is LSN-A-0001 rev C; the sensor board is the assembly LSN-A-0002 rev A (the KiCad skill: bare PCB a custom part, assembled board an assembly). The agent had recommended a new top-assembly PN; kc chose rev C.
- **Not decided:** the REQ-007 limit in mm (set from the board sizes in design); how many units to build.
- **Next:** the design of the change: KiCad sensor board, Fusion housing, BOM with a cheaper memory card, build
  document, TP-002 and the bring-up tool for six sensors. Custom PNs are allocated when the design starts.
- **Earlier today (not this product's time unless said):** LSN issues #9 and #26 closed with links to #8 and #25, late
  (both ECRs were approved earlier); rulebook PR #80 (open tracker items reviewed at release) and other minimalQMS work
  under `qms`; a check of the two B001 units' logs over Tailscale (both running since 2026-12-03; VOC spikes on
  weekday working hours).
- **Time (this ECR's kickoff, the agent's reading: product work):** agent about 0.75 h on requirements and planning;
  human hands-on 0.3 to 0.5 h on requirements, from the message times. The earlier minimalQMS work is `qms` and is not
  estimated here.

## 2026-12-07: design-agent (agent, Claude Code / Claude Fable 5.2), with kc
- **ECR-005 approved and rev B released, on kc's words:** "What was I missing for releasing LSN-A-0001? File looks good, let's close the ECR. I assume your rev documents will be correct. Please approve and release." The agent takes this as
  three things, each named in it: the approval of ECR-005 (pull request #41), closing the change request by merging
  that pull request, and the release of LSN-A-0001 rev B (tag `LSN-A-0001-revB` with a GitHub Release). Done in that
  order after this line was written.
- **How far kc checked rev B, in kc's words:** "File looks good" (which file is not stated) and "I assume your rev
  documents will be correct". The project page says so: the rev B changes were not reviewed in detail.
- **Stamped:** title blocks say Released, 2026-12-07; the files in `03_build_package/` carry `_261207`; inside A02
  the base and lid keep rev A and `_261204`. ECR-005 is `approved`; `plan.yaml` says no change request is open; one
  scorecard row for ECR-005.
- **Not done:** no Fusion milestone `LSN-A-0001 rev B` (Fusion was not open; rev B points at the same version as
  rev A, Fusion LSN-A-0001 v34, and the A02 README says so). Findings ECR5-1 (the listed screw) and ECR5-2 (the
  listed wall supply) stay open for the next build. Parts library PR #32 is not merged.
- **Released as asked:** pull request #41 merged (cb523ba), tag `LSN-A-0001-revB` on that commit, GitHub Release
  `LSN-A-0001-revB` with the seven build-package files and the operating and service guide.
- **For minimalQMS (`qms` time, not on the scorecard): skills stand alone.** kc: "i want the playbook detached as
  much as possible from the rulebook if possible especially for using skills. sometimes i just want to send my
  skills to people so they can use them standalone ... i want it one directional where rulebook can use the playbook
  but not necessarily the other way around. parts library is ok"; then, on putting what ties a skill to minimalQMS in
  one section at its end, "yea i like the section idea". Done in playbook PR #30 (every skill's body free of SOPs,
  gates and repo paths; a closing "Using this with minimalQMS" section), rulebook PR #78 (the repeat-build
  walk-through is `qms/build-more-units.md` in the product template, no longer a playbook skill) and this
  repository's PR #40 (`AGENTS.md` item 7 and that file, copied by hand until the next `copier update`). None merged.
- **Merges, on kc's words:** "As long as we have deviations for the screw and power supply I think we're OK. Yes,
  approve ECR-005. Merge and clean up other branches for the restructure." This answered the agent's question "Merge
  the five open pull requests (rulebook 78, playbook 30, parts library 31 and 32, LSN 40)?". The agent merges those
  five and deletes their branches, and the already merged `ecr/005-rev-b`. ECR-005 was already recorded as approved
  earlier today, on kc's earlier words.
- **What exists for the screw and the supply (so the record matches kc's condition):** the screw has DEV-002 (build
  B001, closed), and from rev B the BOM line allows it. The wall supply has no deviation and needed none: B001 used
  kc's stock supply, which meets the line; its unrecorded source is NC-002. Findings ECR5-1 and ECR5-2 are about what
  the next build orders, and stay open.
- **minimalQMS (`qms` work, not this product): QMS-rev A approved for release, in kc's words:** "QMS rev A is
  approved to release." Read as the approval of the revision. The release pull request is
  https://github.com/kelvinchow23/minimal-qms-rulebook/pull/79 (every SOP `status: released`, the changelog heading,
  the README status; dry run passed: a throwaway project renders, its tracker and release check run, 38 YAML and CSV
  files parse, the template copies are current). Not done on those words, because the rulebook asks for each step
  by name: merging that pull request, the tags `QMS-rev-A` then `1.0.0` with a GitHub Release, and the playbook's
  `QMS-rev-A` tag. Open in other sessions and not in the release unless merged first: rulebook pull request 76 and
  playbook pull request 29.
- **minimalQMS (`qms` work): open pull requests before the release, in kc's words:** "Before releasing, let's clean
  up all branches across the libraries." then "We should merge them first, but review the contents; they should be
  from other chats." The agent read all seven and reported; kc: "Rule 9 is fine. Sure, reword HWS-0003." and "KiCad
  skill is fine; the previous KiCad design wasn't good. I will iterate afterwards and update as needed. Fix
  ECJ-0004. Yes, but remember we prefer Mouser over DigiKey wherever possible." kc merged rulebook 76, playbook 29
  and parts library 33 himself ("I've tried to merge and clean up the plate-resort branches."). Read as the word to
  merge the rest of the reviewed set: parts library 29 (HWS-0003 reworded first), playbook 31, private playbook 19
  and the lab repository's 6. Not covered, so not merged on these words: parts library 34 (the ECJ-0004 fix, opened
  after; the part stays at DigiKey because Mouser does not sell it), the release pull request and the tags.
  Branches already in `main` were deleted in each repository.
- **minimalQMS (`qms` work): the release is held, in kc's words:** "Do everything but publish QMS rev A. I still
  want one last review before we release." Done on those words: this pull request (42) and parts library 34 (the
  ECJ-0004 fix) merged. Held for kc's review: the release pull request (rulebook 79), which is the release itself
  (it sets every SOP to released), and the tags `QMS-rev-A` and `1.0.0`, the GitHub Release and the playbook tag.
  The release pull request is dated 2026-12-07 and is re-dated if it is merged on another day.
- **minimalQMS (`qms` work): QMS-rev A released, on kc's words:** "Reviewed. We should be good enough to release
  rev A." This follows the agent's line to kc that the release means merging the release pull request (rulebook
  79), the annotated tags `QMS-rev-A` then `1.0.0` on the merge commit with a GitHub Release, and the tag
  `QMS-rev-A` on the playbook. kc's review: he read the release branch (`release/qms-rev-a`); how far is not
  stated beyond "Reviewed". Done in that order after this line was written. The parts library is not tagged.
- **This project now runs under QMS-rev A (`1.0.0`), on kc's words:** "Yes, update LSN". `copier update` from
  `2f617c6` to the release, as its own pull request, with no gate group or change request in work. What it
  brought: the forms in `qms/forms/`, `gates.yaml`, and `AGENTS.md` (rule 9: off-the-shelf parts are not tied to
  a gate; one release per piece of work; proofreading quotes). Kept as they were, because they are this project's
  records: `plan.yaml` (only `qms_rev` changed), `scorecard.csv`, `README.md`, `qms/qms-findings.csv`. Not
  migrated to the released forms' newer fields: `plan.yaml` has no `problem` or `addresses`, and the scorecard's
  first column is `iteration`, not `work`. Checks: 55 YAML and CSV files parse; the tracker runs; the release
  check finds nothing blocking; the parts check passes (83 library parts, 3 custom parts, 0 errors).
- **Merge of the update, on kc's words:** "Merge #44". Written before the merge.
- **Time (the agent's estimate; product work, `release`):** agent about 0.5 h; kc under 5 min.

## 2026-12-06: design-agent (agent, Claude Code / Claude Fable 5.2), with kc
- **Change request ECR-005 raised, on kc's words:** "sure raise ECR-005. address all open issues please and thank
  you". Before that kc asked whether the 3MF could simply be added to the released A02 ("i do want it part of A02 so
  can i not just mess with that? just create an ECR i guess but nothing needs to be revved up or does it?"); the
  agent's answer: a released file is not edited, so the assembly and its build document go from rev A to rev B, and
  the printed parts stay rev A. Agent-driven: one request, one approval (the pull request). Not approved yet.
- **What "all open issues" was taken to mean** (the agent's reading; kc corrects it): what the repeat-build trial of
  2026-12-05 found in this product, plus FI-005 and finding B001-C1. Not the design improvements FI-001 to FI-004 and
  FI-006, and not the product software lsn-node: each needs a design change or a unit on a bench.
- **Changed, documents only (no geometry, requirement, test step or limit; nothing built or tested again):**
  - A02 holds the plate both B001 housings were printed from (`LSN-A-0001_plate_P1S_x2_rev_B.3mf`, a copy of
    `builds/B001/B001_print_P1S_3.3mf`), with printer, material, process and "lid turned over" in its README. The
    settings were read from the 3MF itself.
  - New appendix A06: `card_preparation.md` (flash the card, first boot, I2C, install and run the test tool) with
    `bringup.py` and `plot_log.py`. It is not the product software and says so. Every command in it was run on the
    B001 units, but not as one pass on one card; the document says that too.
  - TP-002 rev B: the setup names A06; the tool paths were wrong. The traveller's size check names the calipers,
    EQ-002 (finding B001-C1 closed; NC-003 stays open until the next print log entry).
  - `bom.csv`: `match` and `match_check` replace `exact_part`, with the values kc chose on 2026-12-01 in PR #22
    ("Yes, use them"); line B6 as redline RL-003 left it (class B, to spec). FI-005 closed. A01's Purchasing column
    now says "this MPN" or "to spec: check ...".
  - BOM line H2: any M2 screw 5 to 6 mm long whose head covers the board holes, nylon or stainless, so the stainless
    screw of DEV-002 meets the line and both B001 units meet rev B. The listed and modelled part is still the nylon
    screw, which has not been fitted to a unit. Fusion was not open in this session, so the CAD was not changed:
    finding ECR5-1, for kc to decide.
  - Operating and service guide rev B: its pointer to A06 now leads somewhere. Project page, build-document README,
    plan (`next`) updated.
- **Documents are drafts:** the title blocks say "Draft for approval (ECR-005)" and the files carry no release date.
  On kc's approval the agent stamps them Released with that day's date and regenerates; the tag `LSN-A-0001-revB`
  and its GitHub Release are asked for separately.
- **Not closed, and why:** NC-001 (closes when build B002 has its record before its first order) and the print-log
  half of NC-003 need a build. Finding ECR5-2: the listed wall supply may be 2.4 A where the line asks for 2.5 A
  (its web address says so; not checked).
- **Parts library:** PR #32 there describes ECX-0001 and ECP-0001 as they are bought (to a description), so an
  order sheet no longer shows one 64 GB card and a class A supply. Not merged.
- **Checks:** `build_document.py` ran (every BOM line used once by the steps); the A02 zip holds the plate, both
  STLs, both `.f3d` and the STEP; `requisition.py` on the new `bom.csv` for 5 units gave the same parts plan as on
  2026-12-05; `check.py --repo` 0 errors (with library PR #32 and without); `lifecycle.py --release-check`:
  nothing blocks; every CSV and YAML parses. The PDFs were not looked at page by page: this machine has no PDF
  viewer for the agent, so the HTML previews stand in.
- **Not done:** no `copier update` (the plan still names minimalQMS `2f617c6`, and this change follows the forms
  already here). No scorecard rows: they are added when the change is released.
- **Next:** kc looks over pull request #41 and approves or corrects it.
- **Time (the agent's estimate; all product work, `documentation`):** agent about 1 h; kc 10 to 20 min, from five
  messages.

## 2026-12-05: design-agent (agent, Claude Code / Claude Fable 5.2), with kc
- **README, as kc asked** (session ran past midnight; messages quoted in Q41 and Q42): picture and an objective
  description first, then Build, Tools and equipment, Bill of materials (BOM), Specifications with links to the
  boards, Status, Lessons learned and future improvements; no "why build one", no minimalQMS description, no
  empty headings, no scorecard heading. The Build table has a "Human review" column: how far a person checked
  each document, from what kc said and the build records. The operating and service guide is marked not reviewed
  by a person (kc: "i just opened the operating/servce manual for the first time (didnt even know it existed)"),
  although DR-004 issued it as drafted.
- **Scorecard compiled** (`00_planning/scorecard.csv`) from this log: human 6.8 h, agent at least 28.6 h, 12 days
  from scope to release. Gaps are stated in the file: human time is per day, not per activity; agent time for
  2026-12-03 and 2026-12-04 was not tallied; both include minimalQMS work.
- **Verification made visible** (kc: "it should be design verification/validation. specs and tests that validate it.
  this is not clearly stated anywhere in the project lifecycle dashboard. this should be a table in the readme"):
  each requirement in `requirements.yaml` now carries `result`, `result_note` and `evidence`, taken from DR-004 as
  approved (10 pass, 5 not verified: the software item). The tracker has a "Design verification and validation"
  section and a "Requirements verified" tile; `tools/lifecycle.py` writes the same table into the README, so the
  two cannot drift. Redlines have their own tracker section with was/now (kc: "where are my redlines document").
- **Redlines as marked-up PDFs** (kc: "is there no redlines of like an edited pdf doc thats what i really want";
  "redlines i dont want a table. i want a pdf and the updated version"): `tools/redline_pdf.py` marks the three
  documents as they stood on 2026-12-02 (from git) with each correction in red: old text struck through, its
  number beside it, the new text under the page's content, and a list at the end. In
  `02_design/build_document/redlines/`. The marks were made by the agent from `redlines.csv` after the build; they
  are not kc's hand markup, and the PDFs say so. Four corrections to the parts list are boxed, not struck through
  (the old wording is not printed on that page); RL-001 has no mark (it was already in that version); RL-005 and
  RL-014 are in the software README and the test tool, not in a PDF.
- **Tracker follows the repo** (kc: "it should follow the order of the repo like 0_planning that should come first.
  and each gate should be hyperlink to the section"): sections 00 Planning, 01 Requirements, 02 Design, 03 Build
  package, 04 User documents, Builds, Nonconformances and deviations, All records; each gate links to its section.
  The README's repository table is in the same order and links each folder and its tracker section.
- **"Validation" dropped** (kc: "we dont really do any validation right? its all design verifcation? dont use that
  word if so"): README and tracker say "design verification". No validation activity was defined or run.
- **Tracker link in the README was broken** because the publishing workflow is only on this branch; GitHub Pages
  has nothing to publish until PR #25 is merged.
- **PR #25 merged on kc's word:** "Yes, merge #25" (2026-12-05). Not yet done, each to be asked: the tag
  `LSN-A-0001-revA` with a GitHub Release, and the Fusion milestones.
- **PR #25 merged** (merge commit ee533d8); the tracker is published and the README's links load.
- **minimalQMS PRs merged on kc's word** ("merge minimalqms prs first and playbook and everything honestly do a
  cleanup", 2026-12-05): rulebook #58, #59, #61, #62, #63 (#63 after a conflict in the README template was resolved);
  playbook #23, #24, #25, #26; private playbook #17; locker room #25.
- **Not merged, and why:** PR #22 (BOM `match` / `match_check` columns) was written against the BOM before release;
  it rewords the parts list of the released assembly instructions and A01. Closed, and carried as FI-005 for the next
  revision. PR #24 (Mouser order received) is left open for kc: it gives the received date as 2026-12-02 with a photo,
  where main has 2026-12-01 from kc's recollection, and it carries the order's PO number, which kc has not decided
  to publish.
- **Requirements split into hardware and software** (kc: "split requirements into hardwar e and software. state whats
  in scope of this"): every requirement has `item: hardware` or `item: software`; the file lists the 10 hardware
  requirements first (in scope of the LSN-A-0001 rev A release, all verified), then the 5 software requirements
  (item lsn-node, not in scope, not verified). IDs and statements unchanged. The tracker and the README show two
  tables and count only the hardware. Same rule proposed for every project in rulebook PR #63 (`item` in the
  requirements form; two tables in the README template).
- **Hostname wording corrected, RL-017** (kc: "the hostname we have sincem odified the format did we not?"; "in the
  assembly instructions its still the old one"): the units were renamed on 2026-12-04 to the lab's computer naming
  (`sdl99-pi0-<serial number in lower case>`), but the assembly instructions, the operating guide and the software
  README still said the hostname is the serial number alone. All three now say: the organization's prefix, if it has
  one, then the serial number in lower case, with B001's names as the example. The build package was regenerated on
  2026-12-05 under the same released names (`_rev_A_261204`): this is a correction after the G3 approval and before
  the release is tagged; the revision stays A. Only the preparation note of the instructions changed in content.
- **Dates on the redlines** (kc: "can we add dates to redlines?"): each mark in the marked-up PDFs now carries its
  number and the date it was raised, in the left margin level with the mark; the notes under the page and the list at
  the end carry the dates too, and the list states the date range.
- **Tracker made to read as released** (kc: "to me looking at the dashboard, it cant possibly be ready for release this
  needs to get cleaned up"): a status statement first ("Released: LSN-A-0001 revision A, on 2026-12-04", what is in
  scope, what is carried forward, what is next); the gates as a dated timeline with target against actual; "needs a
  decision" separated from "carried forward"; software requirements shown as out of scope; a key to every kind of
  number (kc: "there are so many different types of numbers ... is this at all defined anywhere?").
- **Risk register brought up to date** (agent, from the records; for kc to check): 7 closed with their evidence, 4
  transferred to the software item, RISK-001 accepted (DR-004, ECR-004: the sensor reads warm, a stated limit).
  **RISK-012 (sensor drift over time) is left open for kc**: a build cannot show it; proposed: accept as a limit of
  relative monitoring. G2R-3 marked later (software item). plan.yaml has a "next" list, written by the agent.
- **Raised for minimalQMS rev A:** https://github.com/kelvinchow23/minimal-qms-rulebook/issues/64 (findings Q44 to Q47).
- **RISK-012 addressed** (kc, 2026-12-05: "risk-012 is something to conisder tracking over a long period of time. maybbe this is where user/servicing needs to come into play about replacing sensors or having a calibration against a known enviornment. i want all risks to be addressed before releasing"): the operating and service guide, section 7, has a drift check (every 6 months, an interval
  proposed by the agent, not from data; results kept in `builds/unit_history.csv`) and says when a sensor board is replaced. RISK-012 closed on
  that control; long-term tracking against a known environment is FI-006 (with FI-003). All 14 risks now have an end status.
- **PR #27 merged on kc's word:** "merge can i see the updated?" (2026-12-05).
- **PR #27 merged** (after kc's word above); the published tracker shows "Released: LSN-A-0001 revision A, on 2026-12-04".
- **Rulebook gaps fixed** (kc: "so the open rulebook gaps can you fix that now?"): rulebook PR #65 (closes issue #64) and
  playbook PR #27, neither merged. The tracker and redline tools were made project-neutral here first (the key uses
  the project code; the release scope is read from plan.yaml "items" and "releases"; redlines.csv gained "document"
  and "find" columns that replace a table hard-coded in the tool) and then copied into the product template. Output
  for LSN is unchanged: same marks, same counts.
- **Merged on kc's word** ("yes merge the rest", 2026-12-05): rulebook PR #65, playbook PR #27, LSN PR #28.
- **PR #24 closed, not merged** (kc: "do we need to be so strict about received dates and pos. i know theres no po. and
  the receive date for like an academic project who cares"): the received date stays as recorded (2026-12-01, kc's
  recollection); no PO number is recorded.
- **Purchasing rule relaxed, drafted** (same words of kc's): rulebook PR #66 makes the PO number, received date and lot
  optional except for class A parts and traced builds; the tracker counts a line as received when it has a quantity.
- **Merged on kc's word** ("Yes, merge both", 2026-12-05): rulebook PR #66 and LSN PR #29.
- **Release tagged on kc's word** ("Yes, tag and release", 2026-12-05): tag `LSN-A-0001-revA` on main at 5310bcc, with a
  public GitHub Release carrying the six build-package files and the operating and service guide
  (https://github.com/kelvinchow23/minimal-qms-hello-pilot-lab-sensor-node/releases/tag/LSN-A-0001-revA). Asset sizes checked against the
  files. Not done: the Fusion milestones (Fusion must be open; waits for kc's word).
- **SD card swap looked at and dropped** (kc: "want to swap sd card to lower cost if pssible", then "nah fuck it"): the
  BOM already allows any 16 GB or larger A1 card; the listed example stays. Nothing changed.
- **PR #30 merged on kc's word:** "yes merge and do fusion milestones" (2026-12-05).
- **Fusion milestones (agent, on the same words), 2026-12-05:** set through the data API without opening or saving any document, because kc had Fusion in use in another session. LSN-0001 Base v8: "LSN-0001 rev A - G3 released". LSN-0002 Lid v7: "LSN-0002 rev A - G3 released". Both are the exported versions. **The assembly milestone "LSN-A-0001 rev A - G3 released" is on v35, not v34.** The release was exported from v34; v35 is a later save by kc ("User Saved") whose content the agent has not compared with v34. The API put the milestone on the latest version when asked for v34. Not changed since: a milestone is never deleted or overwritten without kc's word. Needs kc: leave it, or compare v35 with v34.
- **Assembly v35 compared with v34 (agent), 2026-12-05, on kc's word:** "do the fusion milestones now i think the other job is done for now". Both versions opened, read and closed without saving. They are the same: 139 components with the same part numbers, positions, body volumes, referenced versions, visibility and appearances; 94 timeline items, 23 joints, 2 rigid groups, none unhealthy. v35 is a save with no design change, so the milestone on v35 marks the released design and stays. Milestones now: LSN-A-0001 v35, LSN-0001 v8, LSN-0002 v7, each "<PN> rev A - G3 released". The description field of a version could not be set through the API, so "G3 released" is in the milestone name. kc's open design `assembly_bottom_housing` was left active and unsaved, as found.
- **Tracker and release conditions (agent), 2026-12-05:** on kc's words "this formatting needs fixed", "there should be rules that certain things cant be open before we release in the rulebook" and "the tracker should have collapsable sections ... and maybe a better of table of contents": gate labels fixed, sections fold, contents list at the side, `--release-check` (PR #32); release conditions in SOP-007 section 6 (rulebook PR #67). The release check reports nothing blocking on this repo.
- **PRs #31, #32 and rulebook PR #67 merged on kc's word:** "Yes, merge all three" (2026-12-05), answering "Merge LSN PRs #31 and #32 and rulebook PR #67?".
- **Parts repo renamed (agent, on kc's word), 2026-12-05:** "also change the name locker room back to parts library. locker room is cringe. playbook and rulebook is the extent". kc chose the name minimal-qms-parts-library (and -private). Renamed on GitHub; names and links updated in six PRs (this repo #33, rulebook #68, playbook #28, private playbook #18, parts library #26, private parts library #6), not merged. Earlier records keep the name they were written with. `check.py --repo .`: 0 errors.
- **The six rename PRs merged on kc's word:** "Yes, merge all six" (2026-12-05), answering "Merge the six rename PRs?".
- **minimalQMS findings audit (agent), 2026-12-05:** every row of `qms/qms-findings.csv` checked against the rulebook's main. 28 were already in; 20 were recorded here but never written into the SOPs or the template, and are drafted in rulebook PR #67 (not merged); F16 closes with the QMS rev A tag. Statuses updated. The Q37 row had an unbalanced quote and was repaired (same words, one field). A sample project rendered from the template at PR #67 parses and the tracker runs on it.
- **Changes after release (agent, with kc), 2026-12-05:** kc asked how a new iteration starts and how the repo and tracker handle revision B. The agent first drafted iterations with triggers (rulebook PR #69); kc rejected that: "I hate the 3 or more changes rule get rid of it", "To me it's all ecrs", "This to me is the entire iteration cycle happening again", and "that's one prompt needed to fix this whole thing with a human just looking over all changes". PR #69 was redrafted: after the first release every change is an ECR, the same cycle again for what it changes, run at an involvement level (agent-driven by default: one request, one approval); the ECR line records its source and what it affects. Proposal doc for kc: https://claude.ai/artifact/JxYvEQ9RCTtVwb39uaLsAY. Not built: the tracker's state for a released design with an ECR in work. Not run on a real change yet. Q48.
- **Rulebook PR #69 merged on kc's word:** "Yes, merge #69" (2026-12-05), answering "Merge PR #69 as it stands, or build the tracker state into it first?". Merged 2026-12-05. The 20 findings that waited on rulebook PR #67 are marked fixed in `qms/qms-findings.csv`.
- **copier update to rulebook `2f617c6` (agent, on kc's word), 2026-12-05:** "can we re run the copier just to keep the lab sensor node up to date?". Changed: the forms in `qms/forms/`, `AGENTS.md`, the ECR issue form and PR template, `gates.yaml`, the revision in `plan.yaml` and `.copier-answers.yml`. `00_planning/ecrs.csv` gets the new columns `source`, `affects` and `involvement`; ECR-001 to ECR-004 were raised before those columns existed and are left empty in them, not filled in after the fact. Nine files conflicted (the project's records against the blank template); the project's side was kept in all of them except `AGENTS.md`, which takes the template's text. Nothing released changed: `03_build_package/`, the requirements, the BOM and the tag LSN-A-0001-revA are untouched.
- **Future improvements wording (agent, on kc's word), 2026-12-05:** "future improvmenets are changes that arent critical but could be addressed in the next iteration if changes are to be made anyway". Rulebook PR #70: SOP-004 section 11 and both READMEs.
- **Rulebook PR #70 and LSN PR #34 merged on kc's word:** "Yes, merge both" (2026-12-05), answering "Merge rulebook PR #70 and LSN PR #34?".
- **Tracker: change in progress (agent, on kc's word), 2026-12-05:** "Yes, build it". `tools/lifecycle.py` now shows a released design with a change request raised or in work: the status line names the ECR, what it reopened and has not verified again, and what it affects; an ECR in work does not block itself in `--release-check`, what it reopened does. Tested on a throwaway copy with a made-up ECR-005 that reopened REQ-007 (1 item blocks); with no open ECR the page is as before. Not checked by eye in a browser. Same file in rulebook PR #71. `plan.yaml` `next` reworded: it said "Iteration 2, not started"; it now says no change request is open and lists the same candidates.
- **Rulebook PR #71 and LSN PR #35 merged on kc's word:** "Yes, merge both" (2026-12-05), answering "Merge rulebook PR #71 and LSN PR #35?".
- **Tracker: build package table (agent, on kc's word), 2026-12-05:** "make this one line csv and pdf refer to thte same doc its confusing" and "assembly goes before test?". One row per document with its formats side by side (the traveller's PDF and CSV), and the assembly instructions first, then A01 to A04. Same file in rulebook PR #72.
- **Rulebook PR #72 and LSN PR #36 merged on kc's word:** "yes merge both" (2026-12-05), answering "Merge rulebook PR #72 and LSN PR #36?".
- **Quotes are proofread from here on (kc, 2026-12-05):** kc asked that his spelling be corrected when he is quoted, without changing his meaning. Rulebook PR #73. Earlier quotes in this log stay as typed.
- **Tracker: photos named in a traveller (agent), 2026-12-05:** kc: "traveller seems to reference jpgs but I don't see any in the actual traveller". The filled travellers of B001 name photos in their evidence column as plain file names; the photos are in `builds/B001/`, but the traveller's page did not link or show them. `tools/lifecycle.py` now links each named photo and shows them below the record (unit 1: 6 photos, unit 2: 3). Same file in rulebook PR #74. Not changed: the `photos` row at the end of both travellers is empty; it is left as recorded.
- **Tracker: more links, opening in a new tab (agent), 2026-12-05:** kc: "you should have more links, like if there's a git commit, maybe link it; there are probably other places too that make it easier to follow. And most hyperlinks I would like to open in a new tab". `tools/lifecycle.py` now links a commit of this repository, a pull request of this repository, and record numbers (REQ, RISK, ECR, FI, RL, NC, DEV, DR, TP, AN, B001) to where each is kept, on the dashboard and every record page; links open in a new tab except the contents list, in-page links and the breadcrumb. Known limit: another repository's pull request is left as text only when its repository is named right before "PR". Same file in rulebook PR #74.
- **Rulebook PRs #73 and #74 and LSN PR #37 merged on kc's word:** "Yes, merge all three" (2026-12-05), answering "Merge rulebook PRs #73 and #74 and LSN PR #37?".
- **Preparing QMS-rev A (agent, for minimalQMS), 2026-12-05:** kc: "I will release rev A without going through ECR. I will just do a rev B once I find issues with it. But once we release rev A the other projects I start must comply with rev A while I work on the rev B changes separately". And: "Tag the playbook. The parts library I don't think it will need to be tagged. I want a rule that no part number ever gets deleted. Only mark something obsolete with a reason why (it's a bad part, or it can no longer be purchased, or the supplier is not qualified, something like that) ... Each iteration/ECR should follow a QMS tag version. If I update a new project and there's a new release of the QMS, then we can use the latest one. But in between changes I should always stick with the same one or else it will get confusing ... Fix all this stuff and do an independent agent review while I will do a human review after to get this release". Done, none of it merged: parts library PR #27 (its check fails when a part number is removed, and an obsolete part must give a reason); rulebook PR #75 (part numbers never deleted; a project keeps one minimalQMS release per piece of work; how minimalQMS is released and tagged; `CHANGELOG.md`; the process figure redrawn for the change-request model). Found while testing: the template tool reads only version-number tags, so the release carries two tags, `QMS-rev-A` and `1.0.0`, and a new project records `qms_rev: "1.0.0"`.
- **Independent review of the release candidate (a fresh agent, no memory of the work), 2026-12-05:** 15 findings, each checked against the cited lines. Fixed in rulebook PR #75: the G3 records asked for the release tag before the approval that allows it; an unapproved deviation did not block the release check; a nonconformance marked `later:` blocked it; a failure accepted by a person had no result word (now `accepted: NC-nnn`, not counted as verified); the row for a change request in the release conditions contradicted the tool; "Changes after a gate" contradicted the change-request procedure; three documents still said the session transcript is kept beside the minutes; `qms_rev` examples; the BOM column list did not match the BOM form; file names and the repository layout (filled traveller, `ecrs.csv`, `redlines.csv`, a starter `qms/qms-findings.csv`); README statements that are not true at release. The tracker (`tools/lifecycle.py`, here and in the template) has the three release-check changes; tested on a throwaway copy of this repository with made-up records, and this repository's own check still reports nothing blocking. Left for kc, with a recommendation each: which records the agent-driven level keeps, where incoming inspection results are recorded, how the rulebook's own changes are controlled after the tag, and the `iteration` field. Q49.
- **Four review items decided by kc, 2026-12-05:** "Yes, apply all four", answering "Apply my four recommendations to rulebook PR #75?". Applied in rulebook PR #75, not merged: (1) minimalQMS itself is changed by pull request with a changelog line, merged on kc's words, before and after a release; no ECR for the rulebook. (2) No `iteration` field: it is gone from the plan and the tracker's header, and a scorecard row names its piece of work (`first release` or `ECR-nnn`). (3) At the agent-driven level there is no review record: the worklog and the approval quoted in `plan.yaml`, with `release.yaml` only for a unit that goes to someone else. (4) An incoming inspection result is recorded once, on the filled A05 record (`builds/B00n/incoming_<date>.csv`); `purchases.csv` names that record. This repository's own records are left as they are (its plan keeps `iteration: 1`, its scorecard keeps its column) until its next `copier update`, between pieces of work.
- **Rulebook PR #75, parts library PR #27 and LSN PR #38 merged on kc's word:** "Merge first, then I'll review; give me summary though" (2026-12-05), answering "Merge rulebook #75, parts library #27 and LSN #38 now?". kc's own review of the rulebook follows the merge; QMS-rev A is not tagged.
- **Rulebook documents and tools trimmed (agent, for minimalQMS), 2026-12-05:** kc: "Some of the docs can be removed. I guess interfaces and ISO 9001 map are important, but some were just planning to get to rev A; those can be removed". On the agent's summary of each document kc said: "I agree, do that". Rulebook PR #77 removes `docs/REVIEW-MODEL.md`, `docs/ROADMAP.md` and `docs/HANDOFF.md`, moves the roadmap's list of what comes after rev A into `CHANGELOG.md`, and removes the unused `tools/render_docx.py`. Kept: `INTERFACES.md`, `ISO9001-MAP.md`, `SOURCES.md`, `RATIONALE.md`, the figures, and the other tools.
- **Rulebook PR #77 merged and merged branches deleted on kc's word:** "Merge #77 with render_docx removed and delete the merged branches" (2026-12-05). Deleted, local and on GitHub: the branches already merged into `main` in the rulebook, the parts library and this repository. Not touched: branches with an open pull request, and this repository's two unmerged branches `b001/mouser-received` and `bom/match-columns`.
- **LSN PR #39 merged and two unmerged branches deleted on kc's word:** "Yes, both" (2026-12-05), answering "Merge LSN #39 and delete the two stray LSN branches?". The branches were `bom/match-columns` (PR #22, closed unmerged; its change is carried as FI-005) and `b001/mouser-received` (PR #24, closed unmerged by kc on 2026-12-04). Their commits are no longer on a branch; the closed pull requests remain on GitHub.
- **Building more units through an agent (agent, for minimalQMS), 2026-12-05:** kc asked how seamless it is to build five more units from the release files, "and not just for me. I want someone else in this organization who has access to my private and public files to be able to seamlessly do the exact same thing". Then: "I don't want a build more units [section]. I want the project set up in a way, and the playbook, to be able to do this when someone asks to build more through an agent. Like they would clone this repo and ask 'I want to build more units' and it should be able to walk them through it. 3MF files should be attached to release." Done, none merged: rulebook PR #78 (agent instructions item 7; a repeat build needs no gate and no change request; the proven print plates go into A02 from G3); playbook PR #30 (new `build-more-units` skill; released plates; the slicer reports every plate); parts library PR #31 (the ordering tools find the product repo from the BOM's path); and item 7 in this repository's `AGENTS.md`, word for word as in the template. Tested by a fresh agent on a throwaway copy of this repository for 5 units: it reached an order sheet (5 purchase reqs, CA$727.80 before tax) and five open travellers. Nothing was ordered, and no build B002 was opened here.
- **What the test found in this product, not fixed (each changes a released file, so a change request):** no print plate is in the release (the proven one is `builds/B001/B001_print_P1S_3.3mf`, 2 units per plate); the A02 print note does not say the lid prints flipped; no software or SD-card procedure is released, and the operating guide points to an appendix A06 that does not exist; TP-002 names `tools/bringup.py`, which is in `02_design/test_procedures/tools/`; the nylon screws on the BOM have never been fitted (DEV-002); NC-001 and NC-003 close at the next build; the parts library still describes ECX-0001 and ECP-0001 more narrowly than the released BOM allows.
- **For minimalQMS:** rulebook PR #63 (README template, human review column, G3 checklist, showcase figures). Q42.
- **Next:** kc's word on merging PR #25, the tag and GitHub Release, the Fusion milestones.
- **Time:** agent: not tallied; human: not yet estimated for 2026-12-05. The agent's reading: all of this day's work was on minimalQMS itself (`qms`), none on this product, so nothing is added to the scorecard.

## 2026-12-04: design-agent (agent, Claude Code / Claude Fable 5.2), with kc
- **TP-002 finished from the logs** (kc: "i didnt do the test last night can you do it now"): both units logged
  17.7 h (`builds/B001/bringup_<serial>.csv`); results in `builds/B001/test_results.csv`, judged against the limits
  as approved. Steps 1, 2, 3, 6 pass. Step 4 fails on both (+1 °C took 80 to 100 s, limit 60 s). Step 8 fails on
  temperature in the first hours (B 1.27 °C above A), passes overnight (0.40 °C). Steps 5, 7, 9 (breath, isopropyl)
  not run: hand test used instead. Both units read 4.5 to 5.8 °C above the room thermostat.
- **DEV-001** (open): the test was not run as written. **ECR-004** (raised, issue #26): REQ-003 and REQ-013 changed
  to relative monitoring (respond and recover; difference between units recorded), as kc asked on 2026-12-03 ("yes
  relax the requirmeents please i just want it to capture relative measurmeents"). Requirements, RISK-001 and
  redline RL-015 are changed on this branch; they are in force only when kc approves.
- **Operating and service guide and future improvements list** (kc: "sure draft at gat 2"; "k so no classes"):
  `04_user_documents/LSN-A-0001_operating_and_service_guide_rev_A.md` drafted in one pass from the requirements,
  risks, build and test records (LSN is past G2, so there was no outline stage); `02_design/future_improvements.csv`
  started with FI-001 to FI-004. The forms are proposed in rulebook PR #61 (QMS finding Q38). Not yet reviewed by kc.
- **ECR-004 and DEV-001 approved:** kc, 2026-12-04, in the build session: "yes relax requirmeents approve cr-004 and dev-001". TP-002 entered as passed on both travellers, with the first results kept
  in `test_results.csv`. QMS finding Q39: limits need a stated basis at G1.
- **Redlines RL-002 to RL-015 folded in** (kc: "Fusion is open"): 2 inserts added under the BME280 in Fusion
  (LSN-A-0001 v33: 23 joints healthy, BOM read from the CAD equals `bom.csv` with HWN-0006 x10, nothing hidden, no new
  interference); step 1 re-rendered from v33 with 10 inserts; BOM, steps, TP-002 (6 steps, was 9), software README and
  RISK-014 wording changed; documents regenerated once; all redlines marked incorporated. `bringup.py` now logs every
  5 s (`--every`), appends to a file (`--out`) and can send each reading to a server (`--url`); not yet run on a unit.
  The assembly-instruction PDF in `03_build_package/` could not be overwritten (open in another program on kc's
  computer): it is still the 2026-12-02 copy until that is closed and the generator is run again.
  Later the same day kc closed it ("Closed, regenerate") and the PDF was regenerated, with the redlines folded in and
  the orange pictures.
- **Housing shown in orange** (kc: "i happened to print my case in orange can you update that?"): base and lid given
  an orange appearance (#F75403, the filament in `print_log.csv`) in the assembly only, Fusion LSN-A-0001 v34; part
  designs, STLs and the BOM's "any colour" unchanged; assembly STEP exported again; sources cite v34. Then (kc: "Yes, re-render")
  the cover, the A1 and A2 part pictures and steps 1 and 3 to 7 were rendered again from v34, so they show the orange
  72 mm housing with 10 inserts; callouts and cable paths placed again; step 2 (the Pi alone) kept. Nothing was saved
  in Fusion for this (parts hidden and the joints folder switched off for the renders, then restored; v34 stays the
  saved state).
- **Screw substitution recorded (DEV-002):** kc reported that both B001 units were built with HWB-0001 (M2 x 6 socket
  head cap screw, stainless) in all 8 positions, because the nylon screws (HWB-0036) arrived late. Written after the
  fact as DEV-002, approved in kc's words; travellers' notes and `build.yaml` cite it; the BOM note for H2 names the
  substitute (RL-016); H2 stays HWB-0036 and the nylon screw has not yet been fitted to a unit. Seen in the same
  photo and not on the BOM: heat sinks on both Pis. kc: "no heat sinks are optional i just threw them for fun": not added to the design; noted on both
  travellers as fitted, since the B001 test data was taken with them on. Then kc: "maybe  adeviation is needed too":
  DEV-003 written, then approved by kc: "Yes, approve DEV-003".
- **G3 + G4 review prepared** (kc: "Yes, Gate 3"): `02_design/reviews/DR-004/review.md` (package and minutes in one
  file, decision pending) and a draft `builds/B001/release.yaml`. Five decisions pre-filled; software requirements
  shown as not verified; scorecard not compiled (NC-005). `build.yaml` now lists HWB-0001 as fitted.
  kc could not find DR-004 in the lifecycle tracker ("that is the place i want to see it and make coments"): the
  tracker now lists one-file reviews, shows a review waiting for a decision under "What needs attention", and links
  each review's commentable copy; DR-004 has one (link in the record).
- **kc's comments on the DR-004 review copy, acted on:** (1) purchase lines: Airtable has the four Mouser lines
  (ordered 2026-11-27) with no received date; `purchases.csv` now says received 2026-12-01 from kc's recollection
  ("i think it was received on tuesday this week"), marked as such. (2) "what days am i missing?": human time is
  missing for 2026-11-24, 2026-11-29, 2026-12-03 and 2026-12-04; no entry for 2026-11-25. (3) "then we should run
  the new script. please make sure we still have a continous log": unit A switched to the 2026-12-04 `bringup.py`
  (5 s log, same file and columns; the earlier script kept on the unit as `bringup_old.py`). Log gap on A:
  20:19:15 to 20:19:33 UTC (18 s; longer than needed: the agent's stop command also ended its own session, and the
  new script was started in a second step). The VOC index starts again from 0 at a restart (its baseline lives in
  the running script) and takes about an hour to settle, so unit B is switched about an hour after A. The script
  is started by hand (`nohup`): it does not start again by itself after a power cut.
- **Human time filled in** from kc's answer ("3 was like 0 minutes 4 was like 15. 24 and 29 idk just put 30 each"):
  see the Time lines of 2026-11-24, 2026-11-29 and 2026-12-03. kc: "what happens if someone forgets can you not look
  htrough my chat": yes, and that is how 2026-11-30 to 2026-12-02 were filled; raised for minimalQMS as Q40.
- **Logger starts at boot** (kc: "yes you can power cut if thats a test we havent done yet"): `~/start_bringup.sh`
  on each unit, run by the `ac` user's crontab (`@reboot`); it waits for the clock to be set from the network, then
  appends to the same log. Set on unit A; unit B gets it when it is switched. Not yet tried: nobody has cut the
  power. Restart after a power cut is REQ-009, which belongs to the software item, so this is not a test for DR-004.
- **Units renamed** on the network during this session (by the Pi set-up session, at kc's keyboard): now
  `sdl99-pi0-lsn-a-0001-261202a` and `...b`. `build.yaml` updated. The guide and the build document still say the
  hostname is the serial number in lower case: for kc to decide whether they change.
- **Time:** agent: not tallied; human about 15 min (kc: "4 was like 15").
- **Tracker made clearer** (kc: "It just feels unclear that it's finished because of the status in the lifecycle
  dashboard"): "What needs attention" now says how many items need a person's decision (one: DR-004) and shows the
  nonconformances and findings that the pending review names as "waiting on DR-004", with the proposed disposition,
  instead of each as its own open job. To go into the minimalQMS template with the tracker.
- **G3 and G4 approved (DR-004).** kc, 2026-12-04, about 15:53 EST: "I approve dr-004i have made my comments that's
  you have address". Recorded in `DR-004/review.md` (minutes, decision), `plan.yaml` (G3 and G4 dated 2026-12-04),
  `builds/B001/release.yaml` (released, hardware only) and `build.yaml`. NC-002, NC-004, NC-005 closed; NC-001 and
  NC-003 dispositioned, open until the next build shows the fix works. DEV-001 to DEV-003 closed with the build.
  Findings: G2R-7 closed, B001-C3 carried as FI-001, B001-C1 at the traveller's next revision, G2R-3 stays with the
  software item. Build documents regenerated with status Released; file names now end `_rev_A_261204`. Guide issued
  as drafted. **Error found after the approval:** the review gave the cost as CA$66.23 per unit without saying that it left out
  the Pi and the SD card (from kc's stock); with every part bought it is CA$143.71 (`bom_cost.py`). Corrected in
  the record with a note; told to kc. (The agent first called 66.23 a figure with no source; that was wrong too.)
  README rewritten as kc asked: what it is, why build one, picture, build package, cost table.
  Prices were checked for age (none older than 30 days), not fetched again.
  Not done, each asked of kc separately: Fusion milestones (`<PN> rev A`, G3 released), the tag `LSN-A-0001-revA`
  with a GitHub Release, merging PR #25. The exports were not compared again with the latest Fusion versions.
- **Unit B switched to the new logger** at 21:24 UTC by the timed job: log gap 21:24:48 to 21:24:58 (10 s), same
  file and columns, 5 s log; its VOC index started again from 0. Unit A's index had settled by then (70). Start at
  boot is now set on both units (crontab `@reboot`); still not tried with a power cut.
- **README structure into minimalQMS** (kc: "this should be structured that goes into the rulebook? or that it gets
  copied ove rfor every project these key elements"): rulebook PR #63 (template README with the key sections, a G3
  checklist question, a line in the template's AGENTS.md). Q41. Q40 turned out to be in minimalQMS already (PR #56).
- **Blocked / unsure:** cause of the
  VOC rise on both units at 12:41 UTC (07:41 local) not known.
- **Next:** kc's word on merging PR #25, the Fusion milestones and the tag; unit B's switch to the new logger;
  a power-cut check when kc is at the units; then minimalQMS rev A.

## 2026-12-03: design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed (build):** both B001 units assembled, started 2026-12-02 and finished 2026-12-03 (kc: "they were both
  finished assembly today, both started yesteray"); all 8 screws in on both, REQ-007 size and REQ-005 supply mark
  passed on unit 1 (kc: "100mm caliper check is good. ul is on power supply"). kc 2026-12-03: "Both units done everything looks good"; kc 2026-12-03: "Pis are both images and i2c detects the two sensors".
  Serials `LSN-A-0001-261202A` and `LSN-A-0001-261202B`, dated from the day each build started (step 1, inserts,
  2026-12-02; QMS finding Q37: SOP-002 section 7 does not say which day when a build spans days). Travellers:
  steps 2 to 7, lid and label passed on kc's words and photos (`builds/B001/B001_*.jpg`). Still open: TP-002 steps 2 to 7.
- **SD cards:** first flashed with Raspberry Pi Imager; SSH failed until kc's laptop stopped routing 192.168.1.x
  into Tailscale (an accepted subnet route) and the Pi was on a 2.4 GHz network. I2C turned on, i2c-tools
  installed. `i2cdetect -y 1` hides the SGP40 (it does not answer the default read probe at 0x59);
  `i2cdetect -y -q 1` lists both. kc then reimaged with the lab's provisioning tool (not in this repo). After reimaging, the agent rechecked both
  units over Tailscale SSH with the same quick-write probe from Python (no i2c-tools, sudo needs a password): 0x59 and
  0x77 on both.
- **Redlines RL-009 to RL-012:** TP-002 step 1 command; label shortened to the serial and "Monitoring only",
  on the bottom (kc: "I'm shortening it please update assembly instructions to match"). RL-005 now also says
  Wi-Fi must be 2.4 GHz WPA2.
- **Lifecycle tracker (kc: "i want it today to have a good lifecycle tracker ... for a nontechncial project manager type
  person ... also auditor friendly"):** `tools/lifecycle.py` writes a dashboard (`lifecycle.html`) and a readable page
  per record (`lifecycle/`) from the project records: gates, what needs attention, approvals, reviews, documents,
  builds, changes. Five status colours; gates spelled out with their SOP-004 names; revision in its own column (kc).
  Generated pages are not kept in the repo; `.github/workflows/lifecycle.yml` publishes them with GitHub Pages on
  every change to main (kc: "Yes, use Pages"). To go into the minimalQMS template for every project.
- **Next:** TP-002 (both units side by side, 1 h warm-up). Then fold the open
  redlines in with one PR and regenerate the build documents once.
- **Time:** agent: not tallied; human 0 min (kc, 2026-12-04: "3 was like 0 minutes"; given a day later).

## 2026-12-02: design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed (build):** the 72 mm housings printed on EQ-004 2026-11-30 14:10 to 16:56 (Bambu task history,
  `B001_print_P1S_3.3mf`, 2 bases and 2 lids). kc pressed the inserts: "heat set inserts installed fine no
  melted walls", with a photo (`builds/B001/B001_step1_inserts.jpg`: 4 Pi and 2 per sensor on each base).
  Travellers started, one per unit (`traveller_unit1.csv`, `traveller_unit2.csv`): build B001, commit
  e6772d1, CAD v32, step 1 passed on kc's words, with the reason for the reprint (B001-C2) in its comment.
  Serial numbers are written in at assembly. `build.yaml`: `built_from` now e6772d1 / v32, reprint listed.
  Finding B001-C2 closed as verified on B001.
- **2026-12-01:** kc chose the BOM `match` values as recommended (LSN PR #22, open).
- **Step 4 note:** kc, building: "i would make a note in the assembly instruction that orinetation shouldnt
  matter for the sensor boards. at least i dont think it does because theres symmetry and were not using the
  header pins". Checked in Fusion LSN-A-0001 v32: both boards fit two ways, turned end for end (180 degrees):
  the SGP40's 4 holes are symmetric and its sensor is at the board's centre; the BME280 has 3 holes, and its
  2 holes over the inserts are the diagonal pair that has holes both ways round (turned a quarter turn, one
  insert has no hole over it). Step 4 now says so.
- **Redlines:** kc: "after this you dont have to regenerate each time i might have other fixes to make based on
  the build. it would be nice to keep a running log of the changes with like redlines". From here, fixes found
  in a build go into `02_design/build_document/redlines.csv` and the documents are regenerated once, in one
  PR, when the build is done. kc: "my redlines are like the initial assembly instructions but just crossed
  out and commented on like a side panel": `python redlines.py` writes a marked-up copy of the issued
  instruction (red strike-through and underline in place, comments in the right margin; changes to the BOM
  or software listed at the end). Started
  with RL-001 (the step 4 note, made in this PR) and RL-002 to RL-005 (SD card size, wall supply to spec,
  hostname in lower case, Imager settings in the software README), all open.
- **Assembly, unit 1 (fit check):** kc: "Physically housing is good ports are open lid closes mounting holes in
  right locations wires all reach and can fit inside housing", with 3 photos; "i just installed 2 as a fit check"
  (2 of the 4 Pi screws). Steps 2 to 6 look met on unit 1; recorded on the travellers with the rest of the
  build, not yet. Unit 2 not assembled yet.
- **Redlines RL-006 to RL-008:** kc: "the sparkfun red board we should instlal all4 heat set inserts because there are 3 mounting holes. we dont want ambiguity". B4 gets inserts in all 4 bosses
  (step 1 note, step 4 note, BOM H1 8 to 10; the CAD gets 2 more inserts when they are folded in).
- **Next iteration (finding B001-C3, not now):** kc: "dont do this now but i dont like how the lid has 2
  orientations. we should somehow indicate the orientation of the lid. like  a mating notch and tab on one edge?"
- **Follow-up (tool):** `build_document.py`'s lock check is wrong both ways: it printed "wrote" for PDFs a viewer
  held open, and "LOCKED" for PDFs it had rewritten. Check the PDF text after a run until it is fixed.
- **Next:** traveller steps 2 to 7 (Pi with SD card and SHIM, sensors, cables, lid, power) when the Mouser
  order arrives (not yet received); G2R-7 (M2 screw head on the BME280's 3.3 mm holes) is checked at step 4.
  NC-001 to NC-005 dispositions still open. LSN PR #22 waits for locker room PR #25.
- **Blocked / unsure:** step 1 says "flush and square; none pushed through the floor": kc said "installed
  fine" and the photo shows the inserts seated; the separate points were not stated.
- **Time** (estimated from chat message times, plus bench time kc gave): human about 15 min, LSN
  (2026-12-01: 5 in chat; 2026-12-02: 5 in chat, build 5 at the bench, kc: "like 5 minutes to install
  both"). Agent about 0.6 h, LSN (documentation 0.3 on 2026-12-01, build 0.3).

## 2026-11-30 (BOM sync): ots-library-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** at kc's request ("Yes, fix the LSN BOM"), the off-the-shelf rows of
  `02_design/build_document/bom.csv` now copy the OTS library's purchasing columns exactly.
  - H2 (HWB-0036) broke the McMaster rule: `manufacturer` and `manufacturer_pn` were
    `McMaster-Carr` / `92492A702`; both are now blank (the number stays in `supplier_pn`).
  - Descriptions follow the library's one-line pattern (e.g. "Screw, M2 x 5 mm, pan head
    Phillips, black nylon"; ECX-0001 is SanDisk Extreme PRO, which SDSQXCU is).
  - Prices re-checked 2026-11-30; no price changed, two blanks filled: ECM-0004 25.95 CAD
    (PiShop), ECX-0001 51.53 CAD (Amazon.ca).
  - Part numbers, quantities, refs and notes are unchanged, so the CAD BOM check is not affected.
- **Build package:** regenerated with `build_document.py`, keeping rev A (a documentation
  correction, no change to form, fit or function); A01, the instructions, A03 and A04 PDFs
  rewritten, A02 make files unchanged. B001 was ordered before this; its parts are the same.
- **Checks:** locker room `check.py --repo`: 58 library parts, 3 custom parts, 0 errors; every
  CSV and YAML parses.
- **Next:** none from this change.
- **Time:** agent 0.25 h on documentation; human hands-on: not asked.

## 2026-11-30: design-agent (agent, Claude Code / Claude Fable 5.2), with kc
- **Changed (outside LSN, affects its CAD later):** kc asked for one shared Fusion library of
  off-the-shelf models, shown in the parts catalogue ("Yes, set it up"). The hub already had a shared
  folder `OTS library` beside the LSN folder, with ten McMaster-Carr designs used by another assembly,
  so nothing was created or moved in Fusion. PRs: locker room #23 (`model` and
  `model_source` columns, site column and filter), private library #4 (`models.csv`: where each design
  is in the hub), playbook #18 (fusion-cad rev G: off-the-shelf designs live once in the shared
  folder; `fusion_ots_models.py`), private playbook #13, rulebook #55 (column definition).
- **Merged** on kc's words, 2026-11-30 ("Yes, merge them"): locker room #23, private library #4,
  playbook #18, private playbook #13, rulebook #55. Checks on main after the merges: `check.py --repo`
  0 errors; `sync_template.py --check` current.
- **Merged later** on kc's words ("yes merge both"): LSN #18 (template update to minimalQMS 9cdd78e) and
  lab repository #4 (P1S PLA test print and photo; not yet qualified).
- **Insert tool (B001-C2):** kc measured the iron: "the soldering iron diamter is 8.5mm lets round up to
  9mm. so one of them needs to be moved its too close to a wall". Checked on the released base STL
  against a 9 mm tube: all four BME280 bosses are 3.8 mm from a wall (0.7 mm short), and the two that
  take inserts are a diagonal pair, one beside each wall. They cannot be shifted inside the 28 mm
  sensor bay (board 25.4 mm). Pi port-side bosses are 0.5 mm clear and cannot move (the ports). Finding
  updated with kc's decision to move them; proposed: housing depth 68 to 72 mm.
- **Changed (design, build fix, revision A kept):** kc: "Yes, 72 mm". `box_width` 68 to 72 mm in the
  base and the lid; the Pi bay and partition moved 2 mm with the port wall (`pi_cy`, `partition_y`), so
  the sensor bay is 32 mm and the sensors did not move. LSN-0001 Base v8, LSN-0002 Lid v7, LSN-A-0001
  v32. The snap groove and snap bump sketches had an undimensioned circle that stayed behind when the
  wall moved; both are now dimensioned to the wall and the rim. Checked: timelines healthy, 21 joints
  healthy, BOM read from the CAD equals `bom.csv`, nothing hidden, the STEP names every PN. BME280 bosses
  5.8 mm from both walls on the new STL. Make files re-exported; build document regenerated with the new
  CAD versions, the tool's 9 mm width and a shield note for the Pi port wall (0.5 mm clear) in step 1.
  Step pictures are still the v28 renders. The housings printed 2026-11-28 are superseded.
- **LSN:** its nine off-the-shelf designs (ECM-0001 to 0004, ECP-0001, ECW-0001, ECX-0001,
  HWB-0036, HWN-0006) stay in the product folder's `OTS parts` until
  build B001 is closed, then move to the shared folder. No LSN design, BOM or record changed.
  `check.py --repo`: 58 library parts, 3 custom parts, 0 errors.
- **Next:** unchanged: Monday bench items (cube readings, insert tool measurement B001-C2, M2 screw
  on a BME280 boss), NC dispositions, Mouser receipt. After B001: move the nine designs and check the
  assembly's references.
- **Blocked / unsure:** moving a design between Fusion folders and the references afterwards is not
  tested. The address of the GrabCAD model behind ECM-0004 is not recorded. The iron's tip reach is not
  measured (8.5 mm was read as the heated tube).
- **Later:** kc reviewed the fix ("looks good to me") and discards the four 68 mm housings ("i wil lthrow
  away my previous prints"). The reprint waits for the P1S PETG qualification: kc measures the test cube.
- **Printer test parts:** kc measured both cubes with EQ-002 (PETG 29.95, 29.96, 29.94 mm; PLA 29.99,
  29.86, 29.95 mm; limit 30.0 +/- 0.2) and passed both Benchys ("all pass for benchy"). Lab repository
  PR #5 marks the P1S qualified for PETG and PLA; not merged. New plate sliced from the 72 mm make
  files: `builds/B001/B001_print_P1S_3.3mf`, 2 bases and 2 lids, about 2.6 h, 102 g; not sent.
- **Merged** on kc's words ("Yes, merge all three"): lab repository #5 (P1S qualified for PETG and PLA),
  LSN #19 (the 72 mm housing, make files, build package, plate) and playbook #20 (two Fusion agent
  notes). P1S read idle with PETG HF in AMS 1 slot 1; plate opened in Bambu Connect on kc's "Yes, open
  it". Whether it was started is not known yet.
- **Step 1 wording:** the Kapton shield the agent had written into step 1 is removed (kc: "lets do
  without kapton"). The step keeps the tool's 9 mm width and says to keep it upright at the 2 Pi bosses
  by the port wall (0.5 mm clear). kc then: "add a note about being careful or soemthing to monitor": the
  note now says to take care and watch the wall there, and the step's check adds "walls beside the
  bosses not melted or marked" (it is on the traveller). Build package regenerated.
- **Time** (estimated from the chat's message times, as kc asked on 2026-11-30; split LSN / minimalQMS by
  topic, the agent's reading): human about 47 min: LSN about 25 (design 10: iron size, 72 mm decision,
  review; test 10: cube readings, Benchy; build 5: print hand-off, Kapton note), `qms` about 22 (Fusion parts
  library and catalogue, time-tracking rule, agent-made model list). kc's own guess at 14:29 was "probably
  like 10 minutes". Agent about 4.5 h: LSN 2.5 (design 1.5: widening base, lid and assembly; documentation
  1: make files, build package, records), `qms` 2 (parts library columns and site, Fusion skill rev G,
  time-tracking rule, agent-made list).

## 2026-11-29: design-agent (agent, Claude Code / Claude Fable 5.2), with kc
- **Changed:** kc: "yes merge prs". Merged in order: minimal-qms #49 and #50, lab repository #2, LSN #15
  and #16, playbook #12 and #14, private playbook #11. Before that, playbook #13 (design-for-x skill:
  design for manufacture, assembly and service) on kc's "go ahead". copier update to minimalQMS 9a38e8f
  (this PR): new forms SOP-006-A07 and A08, build record fields; Q33, Q35 and Q36 marked fixed.
- **Later:** kc renamed the repos: minimal-qms is now minimal-qms-rulebook, and minimal-qms-ots-library is
  minimal-qms-locker-room (old addresses redirect; records keep the old names as written). Merged on kc's
  words: the rename PRs, the path for adopting an existing design (rulebook #51), the second-project
  fixes (#53: stock from an unknown source, one findings list, substitutes, template rules), the process
  figure (#54), playbook #15 and #17, lab repository #3 (P1S PETG test printed, cube not measured; PLA
  plate sliced). copier update to minimalQMS 9cdd78e (this PR): template source renamed, new forms
  SOP-003-A04 and SOP-004-A07, plan `origin: new`. LSN's findings list keeps its own IDs.
- **Next:** unchanged from 2026-11-28 (parked until Monday 2026-11-30): insert tool measurement
  (B001-C2), P1S qualification plate, NC dispositions, receipt of the Mouser order. Outside LSN: kc wants
  minimalQMS ready to adopt an existing design as a second project.
- **Blocked / unsure:** nothing new.
- **Time:** agent about 1.5 h (documentation 1, review 0.5); human about 30 min (kc, 2026-12-04: "24 and 29 idk just put 30 each"; a guess given later, not split by activity).

## 2026-11-28: design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** B001 housings printed on EQ-004 (headache, P1S). The first plate failed at layer 1
  (generic start G-code from slice_bambu.py; NC-004); the tool was fixed and the re-sliced plate
  printed 15:29 to 18:07. Bambu Connect hand-off, AMS check and print log tools added
  (private playbook). Suppliers and equipment moved to the private lab repository; supplier
  evidence saved there (Mouser ISO 9001 certificates, PiShop reseller listing, McMaster-Carr
  note). copier update to minimalQMS 349de64 (PR #15).
- **Independent check:** a fresh review-agent checked LSN and the lab repository against the
  procedures and found 11 items; kc: "fix all five", and for this pilot "its ok to open up a bunch
  of noncomfrances because were rewriting the qms as we porgress ... just make a note of it that
  this project was used as part of the process of building the qms". Done: README and plan.yaml
  note; `builds/B001/build.yaml` opened after the fact; NC-001 to NC-005 raised (dispositions
  proposed, for kc); print log carries EQ numbers; rule conflicts sent to minimal-qms PR #50;
  playbook PR #12 and private playbook PR #11; lab repository PR #2 updated (P1S qualification
  evidence, DigiKey evidence pending).
- **Later the same day:** kc on the reprint: "the print came out fine. it printed two full sets".
  Bambu's task history checked: two B001 tasks only (the failed plate and the reprint, 98 g), nothing
  queued; the H2S plates were alternatives and were never sent. Print log, build record and NC-004
  carry the visual check. The P1S qualification stays pending: it rests on the build checks, which
  need the parts in hand (inserts and lid snaps can be checked now; the sensor boards are on order).
- **Insert tool clearance (kc's concern before step 1):** measured on the released base STL; the BME280
  bosses are 3.8 mm (axis to wall) from full-height walls, 18 mm below the rim. Finding B001-C2, open;
  depends on the size of kc's insert tool. No Benchy has been printed on either printer.
- **Printer qualification:** kc: "i would rather it be like some standard test to qualify a printer". The
  rule now qualifies by standard test parts only (a 30 mm cube with calipers and a Benchy by eye), not by a
  product's first article (Q36; minimal-qms PR #50, playbook PR #12). The test plate is sliced for the P1S
  in the lab repository (PR #2), not printed. The B001 parts are
  still checked at traveller steps 1, 4 and 6, but those no longer decide the printer's qualification.
- **Next:** kc decides the NC dispositions; kc says where the Pi and supplies in stock were bought
  (NC-002). Merge order: minimal-qms #49, then #50, then lab repository #2, then copier again in
  LSN. When the Mouser parts arrive: check the printed parts at traveller steps 1, 4 and 6
  (closes G2R-7, NC-004 and the P1S qualification), then assemble B001 and run TP-002.
- **Blocked / unsure:** DigiKey's certificate needs kc to download it (bot check).
- **Parked until Monday 2026-11-30** (kc: "this will wait until monday"). Open then:
  1. Insert tool (B001-C2): kc measures the heater tube's diameter and the fitted M2 tip's reach on the
     light blue Weller iron; the pockets are 18 mm deep, the BME280 bosses 3.8 mm from the walls.
     Depending on that: press the inserts, or change the design and reprint.
  2. P1S qualification: the cube and Benchy plate is sliced (lab repository) and was opened in Bambu
     Connect; not known to be printed. Needs the three cube sizes (EQ-002), the Benchy by eye, a photo.
  3. No background watching of prints (removed at kc's request); kc says when a print has ended.
- **Time:** agent about 5 h (build 2, documentation 2, review 1); human hands-on 1 h for the whole of 2026-11-28 (kc 2026-11-28: "i'd say 1 hour each"; not split by activity).

## 2026-11-27 (late): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** kc signed req 4243 and posted it to the purchasing channel (kc: "ive signed and
  uploaded to slack"). Recorded in `purchasing/purchases.csv` (P-0001 to P-0004, LSN lines only;
  the AS5600 inventory line skipped) and `purchasing/requisitions/4243.csv`. Req PDFs are now
  named `YYYYMMDD_<Vendor>_<initials>_PurchReq.pdf` (private add-on).
- **Next:** read the purchaser's PO number, order date and receipt from Airtable when they are
  there (kc: "we can pull that info in from airtable later"); print the base and lid; build B001.

## 2026-11-27 (evening): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** Fusion milestones made through the API on kc's word ("mark all 3"):
  `LSN-A-0001 rev A - G2 approved for build` (v31), `LSN-0001 rev A - …` (v7), `LSN-0002 rev A -
  …` (v6). Heat-set inserts in kc's stock confirmed as the exact part (kc: "inserts are already
  confirmed"). Airtable lines of order #4243 carry kc's notes ("minimalQMS: LSN-A-0001 build
  B001; ECM-0001" etc.). Req PDF for #4243 generated through Documint by the tool and downloaded
  (`Req 4243 Mouser.pdf`). record_order.py now records only LSN's share of a req (`--plan`).
- **Next:** kc signs and posts req #4243; then the order is recorded (`record_order.py --plan`).
- **Time:** agent about 1 h (purchasing 0.75, design 0.25); human: in the day's 1 h (see the first 2026-11-27 entry).

## 2026-11-27 (later): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** purchasing reworked around one order sheet per build (kc: "it should be a document
  easy to review and check"): `builds/B001/order_sheet.md`, stock count, extras. ECM-0005 AS5600
  added to the OTS library (Mouser 485-6357, CA$8.57, read on mouser.ca); 2 ordered for kc's
  inventory as an extra. Purchase req previewed in live Airtable, then submitted on kc's word
  ("Yes, submit it"): order #4243, Mouser, 5 lines, CA$120.12 before tax (LSN B001 102.98,
  inventory 17.14).
- **Next:** kc opens order #4243, clicks Generate Req, signs and posts it; then the order is
  recorded in `purchasing/` (LSN lines only) with the req number as order_ref.
- **Blocked / unsure:** `record_order.py` records every line of an upload file; the inventory line
  must be left out of LSN's purchases.csv by hand until the tool knows about extras.
- **Time:** agent about 0.75 h (purchasing); human: in the day's 1 h (see the first 2026-11-27 entry).

## 2026-11-27: design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** G2-F1 accepted (kc: "yes accpet it"); G2R-5 monitoring-only statement on the
  cover and label. One findings register, `02_design/reviews/findings.csv` (kc: "where do i
  find this?"); QMS finding statuses updated; Q32. **G2 approved** (kc, 2026-11-27 16:27 EST:
  "i have made my comments and approve."), recorded in DR-003 minutes and plan.yaml; build
  document status "Approved for build". Order files for 2 units drafted with the OTS library's
  requisition.py (PR #17 code): Mouser only, 4 lines. From kc's inventory: Pi, supply, SD card,
  M2 heat-set inserts and M2 x 5 nylon screws (kc: "i also have in inventory the heat sets and
  the nylon screws"); the inserts are an exact part (Tri-Star M20X100C), to be confirmed.
- **Next:** kc marks the Fusion milestones (LSN-A-0001 v31, LSN-0001 v7, LSN-0002 v6, each
  `<PN> rev A`, "G2 approved for build"); kc merges PR #8 and OTS library PR #17; the Mouser
  purchase req through the organization's process; print; build B001.
- **Blocked / unsure:** the Fusion MCP returned no script output this session, so the agent
  could not check for a milestone API. The OTS parts are still `draft` in the library; the
  purchasing skill asks for `released` (kc's active/obsolete question is open).
- **Time:** agent about 0.75 h (review 0.25, documentation 0.25, purchasing 0.25); human hands-on 1 h for the whole of 2026-11-27 (kc 2026-11-28: "i'd say 1 hour each"; not split by activity).

## 2026-11-26 (evening): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** fresh independent review of the package (G2R-1 to G2R-9) recorded in DR-003 with
  kc's decisions. ECR-003 (issue #9; kc: "i would do a hardware bring up test as whats needed to
  check hardware. software should be its own thing"): TP-002 is now the hardware bring-up
  (sensors found, readings, warm-up rise at most 2 °C, response, unit agreement) with
  `tools/bringup.py`; AN-002 shows hardware capability from datasheets (BME280 rev 1.24, SGP40
  v1.2, Pi Zero 2 W brief); REQ-002, 004, 009, 011, 012 and TP-001, 003, 004 move to the
  software item; build package preparation and step 7 no longer need the software. QMS finding
  Q31 (software as its own item).
- **Next:** kc decides G2R-5 (monitoring-only statement) and G2-F1 (5 s interval); then the G2
  question.
- **Blocked / unsure:** OTS lifecycle states (library PR #17), transcripts, deviations before
  QMS-rev A: waiting on kc.
- **Time:** agent about 1 h (review 0.5, documentation 0.5); human: not yet given.

## 2026-11-26 (later): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** minimal-qms PRs #44 (approved for build at G2, released at G3) and playbook #6
  (nothing hidden when saved) merged on kc's instruction ("merge and run copier"); LSN updated
  to minimalQMS 3c041ac. Assembly saved as v31 with the lid shown; STEP re-exported. DR-003: G2
  approves rev A for build; overlap accepted (kc: "overlap is fine"); G2-F2 to F6 and the code
  finding accepted (kc: "yea accept all"). An independent compliance review of LSN against
  minimalQMS and the playbook found requirements.yaml broken (REQ-005 quotes) and REQ-007/008
  and RISK-005/008 still pointing at IC-nnn: fixed. Also fixed: BOM source column names
  (internal_pn, manufacturer_pn), A03 incoming wording, DR-003 checklist, build-document README,
  calipers and weather-station reference in equipment.csv.
- **Next:** a fresh independent review of the current package before the G2 question (kc: "its
  always good to do an independent review before a gate to catch the small mixups").
- **Blocked / unsure:** kc to decide on OTS lifecycle states (library PR #17 open), deviations
  before QMS-rev A, and archived review transcripts.
- **Time:** agent about 1.5 h (documentation 0.5, review 0.5, design 0.5); human: not yet given.

## 2026-11-26: design-agent (agent, Claude Code / Claude Opus 5.5), with kc
Written 2026-11-26 after the fact, from git history and the session, covering the work of
2026-11-24 evening to 2026-11-26 since the last entry. No deviation: kc treats minimalQMS as
pre-rev A for this pilot.
- **Changed (design):** M2 x 5 nylon screws (HWB-0036) into M2 inserts; 2 screws per sensor,
  4 for the Pi (kc: "yea lets do two per sensor. pi can stay 4"); ghost designs for cables,
  SD card and supply, so the whole BOM is read from Fusion. CAD buildability check (order,
  insertion path, tool access, cables, lid, BOM): G2-F6 SD card in at step 2 (applied),
  G2-F7 Pi bay 0.5 mm toward the partition (kc: "f7 yes move it"; base v7, assembly v29),
  G2-F8 rejected (kc: "no lets use two 100mm i'd rather have shorter bom"). Part Number
  properties set (assembly v30, no geometry change); v31 saved with the lid shown, because
  the hidden lid had been left out of the v29 STEP (new fusion-cad rule: nothing hidden when
  saved); assembly STEP re-exported from v31.
- **Changed (verification):** AN-001 ratings checked against manufacturer documents; radio IDs
  corrected; REQ-006 source corrected (ranges were agent proposals); REQ-005 and REQ-007
  first-unit checks, REQ-014 document review. No incoming inspection (kc: critical parts
  only); purchase trace optional; software v0.1.1 stays a draft, not frozen at G2 (kc).
- **Changed (build package):** one controlled document, LSN-A-0001 rev A: assembly
  instructions (cover, 7 picture steps with callouts A/B/H/W) and appendices A01 BOM, A02 make
  files (STL, `.f3d`, STEP), A03 test, A04 traveller (serial, build number, P/F, comments, NC,
  notes and photos). Flat `03_build_package/`; sources in `02_design/build_document/`;
  `parts.csv` dropped (state from git). Draft dated 2026-11-26.
- **Changed (process):** involvement level balanced (kc). minimalQMS PRs #42 and #43 and
  playbook PRs #3, #4, #5 (+ private #5) merged on kc's instruction ("merge all rules and run
  copier"); LSN updated to minimalQMS f0ba1f4 by copier. QMS findings Q20, Q22-Q30 proposed.
- **Next:** kc answers the G2 question (DR-003); then release, milestones, order, print, build.
- **Blocked / unsure:** kc's question on revisions during the first builds (does rev A wait
  until a unit works?) changes what G2 releases; answer before the G2 question.
- **For the next review:** 0.2 mm³ base/Pi PCB overlap; snap fit and Pi-port clearance on
  the test print.
- **Time:** agent about 8.5 h estimated from session activity (design 1.5, documentation 4.5,
  review 1.5, planning 1); human hands-on about 2 h (kc: "like 2 hours hands on but i swear
  most of that time was cleaning up minimalqms"), not split by activity; the share spent on
  the LSN design itself is unknown.

## 2026-11-24 (design): design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** ECR-001 (light) and ECR-002 (VOC, replaces light) raised, approved by kc and
  merged. Parts chosen on Mouser and from kc's inventory; ECM-0001..0004, ECW-0001, ECP-0001,
  ECX-0001 allocated (ots-library PR #10); LSN-A-0001, LSN-0002 Base, LSN-0003 Lid allocated.
  Housing first built with direct modelling (no history), then rebuilt to the playbook
  fusion-cad rev B after kc asked whether the agent followed kc's Fusion practices. Fusion:
  Tech/General/minimal-qms/LSN- Lab Sensor Node (assembly + parts), OTS parts subfolder holds
  ECM-0002 (Adafruit STEP, MIT), ECM-0004 (modelled from the Raspberry Pi mechanical drawing),
  ECM-0001 (outline and 3 holes from SparkFun Eagle file). SD opening moved to the +x wall to
  match the Pi drawing. Interference check: none.
- **Confirmed from supplier data:** SGP40 holes 2.5 mm at 20.32 x 12.7 mm; BME280 holes 3.302 mm,
  only 3 (H1, H2, H4) at 20.32 mm; Pi holes 58 x 23 mm, power port 54 mm from the left edge.
- **Unconfirmed:** Pi connector heights and sizes; SD slot y; BME280 connector sizes; SHIM not
  modelled (no mounting; sits on the header).
- **Open:** SGP40 2.5 mm holes are tight for M2.5 screws; one BME280 boss unused; lid is
  friction fit (no screws); lid copies base parameters; fillets not done; STEP model library
  approach (kc's question) proposed but not started.
- **Then:** kc uploaded a GrabCAD Pi Zero 2 W model; it replaces the drawing-based ECM-0004
  (old file renamed SUPERSEDED, not deleted). It has no GPIO header, so a 2x20 header (black
  plastic, gold pins) was added. It showed the agent had misread the Pi drawing: the SD slot is
  at the mini-HDMI end (-x), so the base SD opening was moved back to the -x wall and centred on
  the real slot; USB and SD heights now come from the model. ECM-0003 Qwiic SHIM modelled from
  SparkFun's Eagle file, on GPIO pins 1-6. Colours: Pi green (GrabCAD), SparkFun boards red,
  Adafruit SGP40 from its STEP. Interference check: no contact with the housing; the SHIM's
  staggered holes grip the pins by design.
- **Then:** at kc's request the front wall now exposes the mini-HDMI and both micro-USB ports
  (one shared opening for the two USB ports; separate ones would leave a 0.4 mm web). kc asked
  about Pi ventilation: agent estimated about 1 W and a 10-20 C internal rise (not measured), so
  no overheating risk, but heat pooling near the sensors (RISK-001). kc approved ("Yes, add
  both"): 5 lid vents over the Pi bay (chimney with the low port openings), and TP-004 (72 h run)
  will log the Pi CPU temperature (vcgencmd measure_temp) with the readings.
- **Then:** kc: "there needs more room between the qwiic sensors. i cant connect a cable between
  the two now". Housing lengthened 75 -> 95 mm (still within REQ-007's 100 mm); BME280 moved to
  x -20 and SGP40 to x +28 (about 23 mm between connectors, about 13 mm beside the BME280 for the
  SHIM cable); vents spread. Found and fixed an agent error: the base Outline sketch had no
  centring constraint (an earlier fix had rolled back unnoticed), so the first 95 mm edit grew
  the box to one side. Now fully constrained and symmetric.
- **Then:** kc: the cutout "can move all the way to the end ... can be minimized". Cable notch
  now flush against the -x end wall, 6 mm wide x 8 mm deep (cable clears the 4 mm lid lip).
- **Then:** kc chose snap detents for the lid ("Snap detents") over screws: 4 half-round bumps
  (r 0.5 mm, 10 mm long) on the lid lip's front and back faces click into 4 grooves (r 0.6 mm,
  11 mm) in the base walls, 2 mm below the rim. Interference while closing = snap_bump_r -
  lip_clearance = 0.3 mm; needs a test print to tune. fusion-cad says printed parts fasten with
  screws into inserts; agent reads a snap detent as not fastening hardware. kc to confirm at G2.
- **Then:** assembly reworked to fusion-cad hard rules (kc: no Move/Position; nothing
  draggable): base grounded, every part on joints to real geometry, imported boards rigidly
  grouped in their designs and in the assembly, timeline ordered insert-then-joint, sketches
  hidden. Agent error found: base and lid edits since their v4 had gone into duplicate open
  copies and never saved. Replayed onto fresh copies: Fusion now LSN-0002 v5, LSN-0003 v5,
  LSN-A-0001 v18; all parts in place. Unexplained 0.2 mm3 base/Pi PCB overlap remains.
- **Then:** G2 package drafted in one pass (kc: research/hobby rigour, speedrun): software
  v0.1.0, TP-001..004, AN-001 (print in PETG), assembly instruction, inspection checks; screws
  HWB-0036 (McMaster 92492A702, black nylon M2 x 6, kc's choice). DR-003 review doc pre-filled.
- **Then:** kc renamed the Fusion parts to LSN-0001 Base and LSN-0002 Lid (separate number
  sequences for parts and assemblies, finding Q20); repo records renamed to match (nothing was
  released). Fusion rebuilt and confirmed saved: LSN-0001 v6 and LSN-0002 v6 (M2 inserts,
  parameters trimmed to 15 and 8, fillets), assembly tree split into Custom parts and OTS parts.
  Agent lesson: part copies opened through the assembly cannot be saved; open parts directly.
- **Next:** software, test procedures TP-001..004, assembly instructions, inspection checks,
  then the G2 review (DR-003).
- **Time:** agent about 2.5 h on design and part selection; human: in the day's 30 min (see the first 2026-11-24 entry).

## 2026-11-24: design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** G1 started on branch `docs/g1-requirements`. kc answered: "Every 10 s,
  2 units", "Any, design decides" (reporting), "Typical breakout" accuracy, "Sits on a bench".
  Drafted `requirements.yaml` (REQ-001 to REQ-010; REQ-009 and REQ-010 agent-proposed) and
  `risks.csv` (RISK-001 to RISK-008, agent-proposed); plan.yaml scope adds 2 units. Independent
  review: G1-F1 to G1-F12. Review package DR-002 and commentable review doc
  (https://claude.ai/artifact/MpbBYcgDyLTVhmGL3apR5x).
- **Then:** kc asked for an open conversation at gate start (saved as a preference; finding
  Q14), then a read-back of what is known. Requirements redrafted from that talk (see DR-002
  package). kc: "please drop labsense, it is unrelated" (the earlier G0 note naming it is
  superseded).
- **Next:** kc decides six items and the twelve findings in the doc; agent updates the records;
  G1 approval question.
- **Blocked / unsure:** nothing; waiting on kc's review.
- **Then:** kc filled in the review doc; agent applied the decisions (d4f73b1) and recorded
  DR-002 minutes. kc asked whether the Pi Zero 2 W radio is certified (agent: believed FCC
  2ABCB-RPIZ2W and ISED 20953-RPIZ2W, from memory; confirm in design; 2.4 GHz only).
- **G1 approved:** kc, 2026-11-24 10:01 EST: "i have reviewed and made my comments, which have
  been updated. approve and continue". Recorded in DR-002 minutes and plan.yaml.
- **Next:** design stage (G2 target 2026-11-26). A-004: kc confirms device onboarding with lab IT.
- **Time:** agent 1.5 h on requirements and review; human about 30 min for the whole of 2026-11-24 (kc, 2026-12-04: "24 and 29 idk just put 30 each"; a guess given later, not split by activity).

## 2026-11-23: design-agent (agent, Claude Code / Claude Opus 5.5), with kc
- **Changed:** G0 scope records drafted from kc's answers: `00_planning/plan.yaml` (goal,
  scope, make/buy, gate target dates), `roles.yaml` (builder, agent tools), `README.md`
  "Why it exists". Review package and draft minutes in `02_design/reviews/DR-001/`.
  Independent review by a fresh subagent session: findings F1–F16; agent QMS findings Q1–Q9.
- **Next:** kc dispositions the findings and answers the G0 approval question. After
  approval: record it in DR-001 minutes and `plan.yaml`, then register `LSN` in the OTS
  library (only if kc asks). Then G1 requirements.
- **Blocked / unsure:** reporting destination and protocol; power supply and cabling
  make/buy; internal auditor not named.
- **Ideas for later gates:** kc prefers a Raspberry Pi Zero 2 W (easy Wi-Fi) with Qwiic
  sensor boards; the existing LabSense stack (`../sensor_prefect_server`, MQTT to
  TimescaleDB) is a possible reporting destination; `../sen55-enviro-sensor` is prior work
  on the same board.
- **For the next review:** findings F1–F16, Q1–Q9 in DR-001.
- **Later the same session:** kc decided F1–F6, F9, F11 and asked the agent to fill in the
  rest ("fill in a lot of these unimportant ones for me and let me figure it out later");
  those are marked *proposed* in DR-001. plan.yaml revised to match (scope states needs, not
  parts; power supply and cabling bought; product goal first). kc wants the formal G0 review
  held later with the package in front of them.
- **Then:** at kc's request, the goal now states both purposes (product, and a simple unit
  iterated to fix minimalQMS); finding Q10 added (G0/G1 split too fine for a small product).
  kc plans to pass G0 and G1 back to back in one sitting.
- **Then:** kc restated the scope: "the scope is just a minimal hardware unit that is
  deployable to self driving labs and can be used as a hardware pilot project to do design
  iterations through this qms". The agent had pulled design detail into G0 by asking
  requirements questions (finding Q11). plan.yaml rewritten to that minimal scope with
  coarse make/buy, as in the draft kc accepted ("Yes, back to back"). The detail moves to
  the G1 notes below; nothing in it is decided.
- **Notes for G1 (from kc's answers on 2026-11-23, not yet requirements):**
  - Senses air temperature, relative humidity and barometric pressure. Light, CO2,
    particulates, VOC and NOx were not selected.
  - Reads every 5 to 10 seconds; firmware detail mattered less to kc than the hardware
    being able to do this.
  - Reports readings over Wi-Fi; destination and protocol undecided (LabSense over MQTT is
    one option).
  - Wall-powered over USB; battery not wanted.
  - Very simple 3D-printed enclosure to keep everything together.
  - 2 to 3 units.
  - No custom PCB: off-the-shelf boards.
  - Part preference for the design stage: Raspberry Pi Zero 2 W with Qwiic sensor boards.
  - Power supply and cables: buy.
  - Self-driving labs as the deployment target is new in kc's restated scope; what that
    means for the unit (mounting, interfaces, environment) is a G1 question.
- **Then:** G0 review moved to a commentable doc (https://claude.ai/artifact/WwepEcjmhVSdb5uHai2ykD;
  finding Q12). kc commented: "i plan to run through this in a week for the first
  iteration. want to get through a second iteration before christmas break". Target dates
  for G1 to G4 moved to 2026-11-24, 11-26, 11-28 and 11-30 (agent's proposed spread).
- **Then:** kc reviewed the doc; decisions recorded in DR-001 minutes (commit 4a40a32).
  kc on dates: "target dates seem ok but may not be feasible". kc wants to place a parts
  purchase this week and will write purchasing work instructions meanwhile, outside this
  repo. Note: under AGENTS.md rule 9, ordering waits until parts are released at G2
  (target 2026-11-26); ordering earlier needs a deviation.
- **G0 approved:** kc answered the approval question "yes  i approve g0  for lsn" at
  2026-11-23 01:40 EST; recorded in DR-001 minutes and plan.yaml. Branch not merged (a human
  merges; there is no remote yet). At kc's request ("Yes, register LSN"), LSN registration
  opened as https://github.com/kelvinchow23/minimal-qms-ots-library/pull/9 (not merged).
- **Next:** G1 requirements and risks from the G1 notes above.
- **Time:** agent 1.25 h (0.5 h planning, 0.75 h review); human hands-on 0.5 h on planning
  and review (kc: "it was like half an hour"; not split by activity).

## YYYY-MM-DD: <who> (human / agent)
- **Changed:** <what, by whom>
- **Next:**
- **Blocked / unsure:**
- **For the next review:**
- **Time:** agent <h> on <activity>; human hands-on <h> on <activity>
