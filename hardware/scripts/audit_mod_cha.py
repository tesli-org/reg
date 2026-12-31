#!/usr/bin/env python3
"""Read-only audit of wires passing through pins and of power/ground connections.

Usage: audit_mod_cha.py <root.kicad_sch> [--json out.json]
Netlists are exported to a temporary directory; source projects are never modified.
"""
import argparse, json, math, os, re, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicad_gen import pin_world_pos

def parse(text):
    tok = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+')
    stack = [[]]
    for m in tok.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append([])
        elif t == ")":
            v = stack.pop()
            stack[-1].append(v)
        else:
            if t.startswith('"'):
                t = t[1:-1]
            stack[-1].append(t)
    return stack[0][0]


def kids(n, key):
    return [c for c in n if isinstance(c, list) and c and c[0] == key]

def kid(n, key, default=None):
    k = kids(n, key)
    return k[0] if k else default

def props(n):
    return {c[1]: c[2] for c in kids(n, "property") if len(c) > 2}

def collect_sheets(root):
    root = os.path.abspath(root)
    base = os.path.dirname(root)
    seen, order = set(), []
    def walk(path):
        path = os.path.abspath(path)
        if path in seen:
            return
        seen.add(path)
        order.append(path)
        tree = parse(open(path, encoding="utf-8").read())
        for s in kids(tree, "sheet"):
            f = props(s).get("Sheetfile")
            if f:
                walk(os.path.join(os.path.dirname(path), f))
    walk(root)
    return order

def load_netlist(root):
    root = os.path.abspath(root)
    with tempfile.TemporaryDirectory(prefix="mod-cha-audit-") as d:
        out = os.path.join(d, "n.xml")
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", out, root],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, cwd=d)
        t = ET.parse(out).getroot()
    pins, comps = {}, {}
    for c in t.iter("comp"):
        comps[c.get("ref")] = {
            "value": c.findtext("value") or "",
            "lib": (c.find("libsource").get("lib") + ":" + c.find("libsource").get("part")) if c.find("libsource") is not None else "",
            "sheet": c.find("sheetpath").get("names") if c.find("sheetpath") is not None else "",
        }
    for n in t.iter("net"):
        for x in n.findall("node"):
            pins[x.get("ref") + "." + x.get("pin")] = {
                "net": n.get("name"), "name": x.get("pinfunction") or "", "type": x.get("pintype") or ""
            }
    return comps, pins

def norm(net):
    return net.split("/")[-1] if net else net

POWER = re.compile(r"^(GND.*|CHASSIS_GND|EARTH|\+.*|VPACK|VBIAS_12V|VBUS.*|USB_VBUS|.*_5V|VBAT.*|VSYS.*|3V3.*|5V.*)$", re.I)

def is_power(net):
    n = norm(net)
    return bool(POWER.match(n)) and not n.startswith("unconnected-")

def interior(p, a, b, eps=0.005):
    px, py = p
    ax, ay = a
    bx, by = b
    dx, dy = bx-ax, by-ay
    L2 = dx*dx + dy*dy
    if L2 < 1e-12:
        return False
    if math.hypot(px-ax, py-ay) <= eps or math.hypot(px-bx, py-by) <= eps:
        return False
    t = ((px-ax)*dx + (py-ay)*dy) / L2
    if t <= 0 or t >= 1:
        return False
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy)) <= eps

def sheet_pins(tree):
    libdefs = {}
    ls = kid(tree, "lib_symbols", [])
    for lib in kids(ls, "symbol"):
        pins = []
        def walk(n):
            for c in n:
                if isinstance(c, list) and c:
                    if c[0] == "pin":
                        at = kid(c, "at")
                        nm = kid(c, "name")
                        num = kid(c, "number")
                        unit = None
                        pins.append({"x": float(at[1]), "y": float(at[2]),
                                     "name": nm[1] if nm else "", "num": num[1] if num else "",
                                     "type": c[1], "unit": CURRENT[0]})
                    elif c[0] == "symbol":
                        m = re.search(r"_(\d+)_(\d+)$", c[1])
                        old = CURRENT[0]
                        CURRENT[0] = int(m.group(1)) if m else 0
                        walk(c)
                        CURRENT[0] = old
        CURRENT = [0]
        walk(lib)
        libdefs[lib[1]] = pins

    out = []
    for s in kids(tree, "symbol"):
        at = kid(s, "at")
        x, y = float(at[1]), float(at[2])
        ang = float(at[3]) if len(at) > 3 else 0
        mir = kid(s, "mirror")
        libid = kid(s, "lib_id")[1]
        libname = kid(s, "lib_name")
        key = libname[1] if libname else libid
        pr = props(s)
        ref = pr.get("Reference", "?")
        unitn = int(kid(s, "unit", [0, "1"])[1])
        for p in libdefs.get(key, []):
            if p["unit"] not in (0, unitn):
                continue
            wx, wy = pin_world_pos(x, y, ang, mir[1] if mir else None, p["x"], p["y"])
            out.append({"ref": ref, "pin": p["num"], "name": p["name"], "type": p["type"],
                        "x": wx, "y": wy, "lib": libid, "value": pr.get("Value", "")})
    for s in kids(tree, "sheet"):
        name = props(s).get("Sheetname", "?")
        for p in kids(s, "pin"):
            at = kid(p, "at")
            out.append({"ref": "SHEET[" + name + "]", "pin": p[1], "name": p[1], "type": "sheet",
                        "x": float(at[1]), "y": float(at[2]), "lib": "sheet", "value": ""})
    return out

def merge_segments(segments):
    lines, other, out = {}, [], []
    for a, b in segments:
        if abs(a[1]-b[1]) < 0.001:
            lines.setdefault(("h", round(a[1], 3)), []).append(sorted([a[0], b[0]]))
        elif abs(a[0]-b[0]) < 0.001:
            lines.setdefault(("v", round(a[0], 3)), []).append(sorted([a[1], b[1]]))
        else:
            other.append((a, b))
    out.extend(other)
    for (orient, c), spans in lines.items():
        spans.sort()
        groups = []
        for lo, hi in spans:
            if groups and lo <= groups[-1][1] + 0.001:
                groups[-1][1] = max(groups[-1][1], hi)
            else:
                groups.append([lo, hi])
        for lo, hi in groups:
            out.append(((lo, c), (hi, c)) if orient == "h" else ((c, lo), (c, hi)))
    return out

def audit(root):
    comps, netpins = load_netlist(root)
    wires_hits = []
    power_net_names = set()
    files = collect_sheets(root)
    for fn in files:
        tree = parse(open(fn, encoding="utf-8").read())
        pins = sheet_pins(tree)
        for p in pins:
            if p["lib"].startswith("power:") and not p["lib"].endswith("PWR_FLAG"):
                power_net_names.add(p["value"])
        segments = []
        for w in kids(tree, "wire"):
            pts = kid(w, "pts")
            a = tuple(map(float, pts[1][1:3]))
            b = tuple(map(float, pts[2][1:3]))
            segments.append((a, b))
        # The generator splits wires wherever a pin lies on them. Merge collinear,
        # contiguous segments so a pin hidden by such a split is still detected.
        for a, b in merge_segments(segments):
            for p in pins:
                if interior((p["x"], p["y"]), a, b):
                    key = p["ref"] + "." + p["pin"]
                    direct = any(interior((p["x"], p["y"]), sg[0], sg[1]) for sg in segments)
                    wires_hits.append({
                        "file": os.path.basename(fn), "wire": [list(a), list(b)],
                        "ref": p["ref"], "pin": p["pin"], "pin_name": p["name"],
                        "at": [p["x"], p["y"]],
                        "component": p["value"],
                        "net": netpins.get(key, {}).get("net", ""),
                        "kind": "single segment" if direct else "contiguous collinear segments"
                    })

    def power(net):
        return norm(net) in power_net_names or is_power(net)

    power_hits = []
    suspicious = []
    for key, info in netpins.items():
        ref, pin = key.rsplit(".", 1)
        c = comps.get(ref, {})
        if not power(info["net"]):
            continue
        row = {"ref": ref, "pin": pin, "pin_name": info["name"], "type": info["type"],
               "component": c.get("value", ""), "net": info["net"], "sheet": c.get("sheet", ""), "reasons": []}
        name = info["name"].upper()
        net = norm(info["net"]).upper()
        ground = net.startswith("GND") or net == "CHASSIS_GND"
        ic = bool(re.match(r"^(U|Q|D|J|RV)\d", ref))
        gname = bool(re.match(r"^(GND.*|VSS.*|V-|AGND.*|DGND.*|EP|PAD|PGND.*)$", name))
        pname = bool(re.match(r"^(\+.*|VCC.*|VDD.*|V\+|VIN.*|IN\d*|AVDD.*|DVDD.*|IOVDD.*|USB_VDD.*|ADC_VREF.*|VREG.*|VBAT.*|VS.*)$", name))
        if info["type"] == "no_connect":
            row["reasons"].append("no-connect pin tied to power")
        if ic and ref.startswith("U"):
            if ground and not gname:
                row["reasons"].append("IC non-ground pin on ground")
            elif not ground and gname:
                row["reasons"].append("IC ground pin on positive rail")
            elif not ground and not pname and info["type"] not in ("power_in", "power_out"):
                row["reasons"].append("IC signal pin on positive rail")
        power_hits.append(row)

    shorted = []
    for ref, c in comps.items():
        cp = {k.rsplit(".", 1)[1]: v for k, v in netpins.items() if k.rsplit(".", 1)[0] == ref}
        if re.match(r"^(R|C|FB|L|D|F)\d+$", ref) and len(cp) == 2:
            nets = [v["net"] for v in cp.values()]
            if nets[0] == nets[1]:
                shorted.append({"ref": ref, "component": c["value"], "net": nets[0], "sheet": c["sheet"]})
    return {"root": os.path.abspath(root), "files": [os.path.basename(f) for f in files],
            "wire_through_pin": wires_hits, "power_connections": power_hits,
            "shorted_two_terminal": shorted, "components": comps, "pins": netpins}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--json")
    ap.add_argument("--reference", help="Reference root schematic (r1b) to compare common refdes/pins")
    args = ap.parse_args()
    r = audit(args.root)
    print("=== " + r["root"])
    print("Sheets:", ", ".join(r["files"]))
    print("Wire interiors through pins:", len(r["wire_through_pin"]))
    for h in r["wire_through_pin"]:
        print("  {file}: {wire} -> {ref}.{pin} ({pin_name}) [{component}] at {at}, net {net} [{kind}]".format(**h))
    print("Shorted two-terminal parts:", len(r["shorted_two_terminal"]))
    for h in r["shorted_two_terminal"]:
        print("  ", h)
    flagged = [h for h in r["power_connections"] if h["reasons"]]
    print("IC pins on power that are not obviously supply/ground pins:", len(flagged))
    for h in flagged:
        print("  {sheet} {ref}.{pin} ({pin_name}, {type}) [{component}] -> {net}: {reasons}".format(**h))
    if args.reference:
        ref = audit(args.reference)
        diffs = []
        for key, info in r["pins"].items():
            rf = key.rsplit(".", 1)[0]
            if key not in ref["pins"]:
                continue
            if r["components"].get(rf, {}).get("lib") != ref["components"].get(rf, {}).get("lib"):
                continue
            old = ref["pins"][key]["net"]
            new = info["net"]
            if norm(old) != norm(new) and (is_power(old) or is_power(new)):
                diffs.append({"pin": key, "component": r["components"][rf]["value"], "name": info["name"],
                              "reference_net": old, "net": new})
        r["reference_power_diff"] = diffs
        print("Power/ground differences vs reference for matching components:", len(diffs))
        for d in diffs:
            print("  {pin} ({name}) [{component}]: reference {reference_net} -> {net}".format(**d))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(r, f, indent=2)

if __name__ == "__main__":
    main()

