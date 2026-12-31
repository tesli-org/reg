#!/usr/bin/env python3
"""Export PDFs, BOMs, netlists and ERC reports for the three r2 projects."""
import os, subprocess, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run(*args):
    subprocess.run(["kicad-cli", "sch", *args], check=True, stdout=subprocess.DEVNULL)

for p in ("main", "mod-cha", "mod-chb"):
    root = os.path.join(BASE, p, p + ".kicad_sch")
    pre = os.path.join(BASE, p, "reg-v2-" + p)
    run("export", "pdf", "-o", pre + ".pdf", root)
    run("export", "bom", "--exclude-dnp", "--fields", "Reference,${QUANTITY},Value,Footprint,MPN",
        "--labels", "References,Qty,Value,Footprint,MPN",
        "--group-by", "Value,Footprint,MPN", "--sort-field", "Reference", "--sort-asc",
        "--ref-delimiter", " ", "--ref-range-delimiter", "-", "-o", pre + "-bom.csv", root)
    run("export", "netlist", "--format", "kicadxml", "-o", pre + "-netlist.xml", root)
    if p == "mod-chb":
        run("export", "netlist", "--format", "kicadxml", "-o", pre + ".net", root)
    erc = os.path.join(BASE, p, "erc-report.rpt" if p == "main" else "erc-report-" + p + ".rpt")
    run("erc", "--severity-all", "-o", erc, root)
    if p == "main":
        run("erc", "--severity-all", "--format", "json", "-o", os.path.join(BASE, p, "erc-report.json"), root)
    with open(erc, encoding="utf-8") as f:
        summary = [l.strip() for l in f if "ERC messages:" in l]
    print(p, "; ".join(summary))
