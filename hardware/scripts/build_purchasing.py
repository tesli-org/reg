#!/usr/bin/env python3
"""Build DigiKey purchasing files for one r2 unit from exported XML netlists."""
import os, csv, json, re, collections
import xml.etree.ElementTree as ET
from decimal import Decimal, ROUND_HALF_UP

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "purchasing")
PROJECTS = ["main", "mod-cha", "mod-chb"]
PREFIX = {"main": "MAIN", "mod-cha": "CHA", "mod-chb": "CHB"}

def money(x):
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def natural(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]

def footprint_issue(fp, pkg, m):
    if m == "EEE-FK1V470P":
        return "Polarized electrolytic; change nonpolarized symbol and 1210 footprint."
    if pkg in ("0402", "0603", "0805", "1206", "1210"):
        found = re.search(r"_(0201|0402|0603|0805|1206|1210)_", fp)
        if not found or found.group(1) != pkg:
            return "Schematic footprint does not match purchased " + pkg + " package."
    if m == "B32529C0105J000" and "C_Rect_L7.3mm_W4.5mm_P5.00mm" not in fp:
        return "Film capacitor footprint needs correction."
    return {
        "USB4105-GF-A": "USB-C substitute requires the GCT manufacturer footprint.",
        "FTS-105-01-L-DV-A-P-TR": "Different Samtec series; check recommended land pattern.",
        "SRN4018-220M": "Different inductor manufacturer; check Bourns land pattern.",
        "5015": "Keystone 5015 requires its own land pattern if fitted; alternatively use bare PCB pads.",
    }.get(m, "")

def main():
    def js(name):
        with open(os.path.join(OUT, name), encoding="utf-8") as f:
            return json.load(f)
    with open(os.path.join(OUT, "reference-r1b-digikey-order.csv"), newline="", encoding="utf-8") as f:
        old = {r["MPN"]: r for r in csv.DictReader(f)}
    aliases = js("reference-r1b-substitutions.json")
    verified = js("digikey-verified.json")
    packages = {"ADS1115IDGSR": "VSSOP-10", "RC0402FR-074M7L": "0402", "RC0402FR-071M2L": "0402",
                "BSS138LT1G": "SOT-23", "BHR-12-VUA": "Through-hole 2x6 2.54 mm",
                "FCS-12-SG": "IDC 12-position", "63911215521CAB": "12-conductor ribbon, 1 m piece",
                "MS548-10S": "54.8 x 40.8 x 11 mm shield"}
    catalog = {}
    for m, r in old.items():
        catalog[m] = dict(dk=r["DigiKey_PN"], manufacturer=r["Manufacturer"], description=r["Description"],
                          package=r["Package"], prices=[[int(r["Qty"]), float(r["Unit_Price_USD"])]],
                          stock=r["Stock_Status"], source="r1b purchasing")
    for m, v in verified.items():
        prev = catalog.get(m)
        if prev:
            assert prev["dk"] == v["dk"], (m, prev["dk"], v["dk"])
        catalog[m] = dict(dk=prev["dk"] if prev else v["dk"], manufacturer=v["manufacturer"],
                          description=v["description"], package=packages[m], prices=v["prices"],
                          stock="in stock (%d)" % v["stock"], source="DigiKey verified 2026-12-30")

    boards = {p: collections.OrderedDict() for p in PROJECTS + ["cables"]}
    mismatches = []

    def add(board, ref, m, sm="", fp=""):
        g = boards[board].setdefault(m, dict(refs=[], schematic=set(), footprints=set()))
        g["refs"].append(ref)
        if sm: g["schematic"].add(sm)
        if fp: g["footprints"].add(fp)

    for p in PROJECTS:
        t = ET.parse(os.path.join(BASE, p, "reg-v2-" + p + "-netlist.xml")).getroot()
        for c in sorted(t.iter("comp"), key=lambda c: natural(c.get("ref"))):
            ref = c.get("ref")
            props = {x.get("name") for x in c.findall("property")}
            if props & {"dnp", "exclude_from_bom"}:
                continue
            sm = next((x.text or "" for x in c.findall("./fields/field") if x.get("name") == "MPN"), "")
            fp = c.findtext("footprint") or ""
            if sm in catalog:
                m = sm
            elif p == "main" and ref in aliases and aliases[ref]["from"] == sm:
                m = aliases[ref]["to"]
            elif p == "mod-cha" and ref == "SH1" and not sm:
                m = "MS548-10S"
            else:
                raise SystemExit("Unmapped part: %r" % ((p, ref, sm),))
            add(p, ref, m, sm, fp)
            issue = footprint_issue(fp, catalog[m]["package"], m)
            if issue:
                suggested = aliases.get(ref, {}).get("suggested", "") if p == "main" else ""
                if m == "5015":
                    suggested = "TestPoint:TestPoint_Keystone_5015"
                elif pkg_match := re.search(r"^(Resistor|Capacitor|Inductor)_SMD:", fp):
                    size = catalog[m]["package"]
                    codes = {"0402": "0402_1005Metric", "1206": "1206_3216Metric", "0805": "0805_2012Metric"}
                    prefix = {"Resistor": "R", "Capacitor": "C", "Inductor": "L"}[pkg_match.group(1)]
                    if size in codes:
                        suggested = pkg_match.group(0) + prefix + "_" + codes[size]
                if m == "EEE-FK1V470P":
                    suggested = "Capacitor_SMD:CP_Elec_6.3x5.8 (verify against Panasonic drawing)"
                mismatches.append([p, ref, fp, m, catalog[m]["package"], issue, suggested])

    for i in range(4):
        add("cables", "CABLE%d-IDC%d" % (i//2+1, i%2+1), "FCS-12-SG")
    add("cables", "CABLE1-CABLE2-RIBBON", "63911215521CAB")

    fields = ["RefDes", "Required_Qty", "Qty", "DigiKey_PN", "MPN", "Manufacturer", "Description", "Package",
              "Unit_Price_USD", "Ext_Price_USD", "Stock_Status", "Price_Source", "Schematic_MPN",
              "Schematic_Footprint", "Note"]

    def price(m, q):
        ps = sorted(catalog[m]["prices"])
        eligible = [x for x in ps if x[0] <= q]
        return (eligible[-1] if eligible else ps[0])[1]

    combined = collections.OrderedDict()
    for b, gs in boards.items():
        for m, g in gs.items():
            c = combined.setdefault(m, dict(refs=[], schematic=set(), footprints=set()))
            c["refs"] += [(PREFIX[b] + "-" if b in PREFIX else "") + r for r in g["refs"]]
            c["schematic"] |= g["schematic"]
            c["footprints"] |= g["footprints"]

    def make(gs, scope):
        result = []
        for m, g in gs.items():
            c = catalog[m]
            req = len(g["refs"])
            cheap = any(q <= 10 and p < .10 for q, p in c["prices"])
            qty = max(10, req) if cheap else req
            notes = []
            if qty > req:
                notes.append("Sub-$0.10 part rounded to 10; %d spare." % (qty-req))
            if m == "63911215521CAB":
                qty = 10
                notes.append("One unit is a pre-cut 1 m piece; one piece makes both cables. Lowest listed DigiKey price is for 10 ($2.147 each); verify minimum at checkout. 9 pieces spare.")
            sch = sorted(g["schematic"])
            if any(x != m for x in sch):
                notes.append("Retained r1b purchasing substitution; schematic MPN: " + ", ".join(sch) + ".")
            if m == "MS548-10S" and scope in ("mod-cha", "combined"):
                notes.append("Provisional for mod-cha SH1, which has no schematic MPN; confirm fit.")
            mm = [x for x in mismatches if x[3] == m and (scope == "combined" or x[0] == scope)]
            if mm:
                notes.append("Footprint/symbol check: " + ", ".join((PREFIX[x[0]] + "-" if scope == "combined" else "") + x[1] for x in mm) + ".")
            if m == "EEE-FK1V470P":
                notes.append("Connect positive terminal to +VSW.")
            if m == "W25Q16JVSSIQ":
                notes.append("Obsolete but in stock per r1b purchasing data.")
            u = price(m, qty)
            result.append(dict(RefDes=",".join(g["refs"]), Required_Qty=req, Qty=qty, DigiKey_PN=c["dk"],
                               MPN=m, Manufacturer=c["manufacturer"], Description=c["description"],
                               Package=c["package"], Unit_Price_USD="%.5f" % u,
                               Ext_Price_USD=str(money(Decimal(qty)*Decimal(str(u)))),
                               Stock_Status=c["stock"], Price_Source=c["source"],
                               Schematic_MPN=";".join(sch), Schematic_Footprint=";".join(sorted(g["footprints"])),
                               Note=" ".join(notes)))
        return result

    def save(scope, rs):
        suffix = "" if scope == "combined" else "-" + scope
        with open(os.path.join(OUT, "digikey-order" + suffix + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rs)
        with open(os.path.join(OUT, "digikey-quick-add" + suffix + ".txt"), "w", encoding="utf-8") as f:
            for r in rs:
                f.write("%d, %s, %s\n" % (r["Qty"], r["DigiKey_PN"], r["RefDes"].replace(",", " ")))

    data = {b: make(gs, b) for b, gs in boards.items()}
    data["combined"] = make(combined, "combined")
    for b, rs in data.items():
        save(b, rs)
    total = lambda rs: sum((Decimal(r["Ext_Price_USD"]) for r in rs), Decimal("0"))

    alloc = {b: Decimal("0") for b in boards}
    fitted = {b: 0.0 for b in boards}
    for r in data["combined"]:
        m = r["MPN"]
        owners = [b for b in boards if m in boards[b]]
        remaining = Decimal(r["Ext_Price_USD"])
        for i, b in enumerate(owners):
            n = len(boards[b][m]["refs"])
            fitted[b] += n * float(r["Unit_Price_USD"])
            if i == len(owners)-1:
                share = remaining
            else:
                share = money(Decimal(r["Ext_Price_USD"]) * n / int(r["Required_Qty"]))
                remaining -= share
            alloc[b] += share

    with open(os.path.join(OUT, "footprint-mismatches.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Project", "RefDes", "Schematic_Footprint", "Purchase_MPN", "Purchase_Package", "Issue",
                    "Previously_Suggested_Footprint"])
        w.writerows(mismatches)

    lines = [
        "# REG r2 purchasing summary: one complete unit", "",
        "One unit = main + mod-cha + mod-chb + two module cables. USD, excluding shipping, tax and tariffs.",
        "Use **digikey-order.csv** or **digikey-quick-add.txt** (Qty, DigiKey PN, RefDes) to order a complete unit.",
        "Per-board files are standalone orders. Parts below $0.10 are rounded up to 10; combining boards avoids duplicate rounding.",
        "Combined reference designators are prefixed MAIN-, CHA- and CHB-. DNP and excluded parts are not ordered.", "",
        "| Board | Lines | Fitted parts | Standalone order | Fitted-part cost at combined prices | Share of combined order |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for b in list(boards) + ["combined"]:
        rs = data[b]
        if b == "combined":
            label, fit, allc = "**Combined unit**", sum(fitted.values()), sum(alloc.values())
        else:
            label, fit, allc = b, fitted[b], alloc[b]
        lines.append("| %s | %d | %d | $%.2f | $%.2f | $%.2f |" % (
            label, len(rs), sum(r["Required_Qty"] for r in rs), total(rs), fit, allc))
    lines += [
        "", "**Combined DigiKey order: $%.2f.** Sum of standalone board and cable orders: $%.2f." % (
            total(data["combined"]), sum(total(data[b]) for b in boards)),
        "Surplus parts in the last column are allocated in proportion to each board's required quantity.", "",
        "## Cables and shields", "",
        "- 4 x Adam Tech BHR-12-VUA headers (2057-BHR-12-VUA-ND): two on main, one on each module; included in board orders.",
        "- 4 x Adam Tech FCS-12-SG IDC sockets (2057-FCS-12-SG-ND): two per cable.",
        "- Wurth 63911215521CAB (732-11802-ND): each unit is one pre-cut **1 m** (3.28 ft) 12-conductor ribbon, sold as bagged pieces. One piece makes both cables.",
        "  DigiKey shows prices for 10 ($2.147 each, $21.47), 30 ($1.89067) and 50 ($1.59600); no single-piece price was shown.",
        "  The order lists 10. Check at DigiKey whether fewer can be ordered.",
        "- **mod-cha SH1** has no MPN. A second Masach MS548-10S (2333-MS548-10S-ND, $3.46) is included provisionally; confirm that it fits.",
        "", "## Price and stock sources", "",
        "- New parts, connectors, cable, shield and BSS138: DigiKey US product pages, 2026-12-30; see digikey-verified.json.",
        "- Other carried-over parts: r1b purchasing data from 2026-12-29/30, priced at the r1b order quantities; not all rechecked.",
        "- Previous r1b purchasing substitutions on the main board are retained. See footprint-mismatches.csv before layout.", "",
    ]
    with open(os.path.join(OUT, "purchasing-summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines[:18]))
    print("Footprint issues:", collections.Counter(x[0] for x in mismatches))

if __name__ == "__main__":
    main()
