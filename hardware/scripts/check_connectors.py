#!/usr/bin/env python3
"""Regenerate connector JSON files from current schematics and compare all four connectors.

Usage: check_connectors.py [--from-json]
  --from-json  skip regeneration and check the existing verify/*.json files only.
Output is written to verify/connector-check.txt. Exit status is nonzero on failure.
"""
import argparse, json, os, subprocess, sys, tempfile, traceback
import xml.etree.ElementTree as ET

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERIFY = os.path.join(BASE, "verify")
EXPECTED = {
    "1": "VPACK", "2": "GND", "3": "+5V", "4": "GND", "5": "+3V3", "6": "GND",
    "7": "RNG_OUT", "8": "GND", "9": "CH_EN", "10": "SDA", "11": "SCL", "12": "GND",
}
COMMON = {"+VSW": "VPACK", "VPACK": "VPACK", "GND": "GND", "+5V": "+5V", "+3V3": "+3V3"}
MAPS = {
    "main J2": dict(COMMON, RNG_A="RNG_OUT", CH_EN_A="CH_EN", I2C0_SDA="SDA", I2C0_SCL="SCL"),
    "main J3": dict(COMMON, RNG_B="RNG_OUT", CH_EN_B="CH_EN", I2C1_SDA="SDA", I2C1_SCL="SCL"),
}
for m in ("mod-cha J1", "mod-chb J1"):
    MAPS[m] = dict(COMMON, RNG_OUT="RNG_OUT", CH_EN="CH_EN", SDA="SDA", SCL="SCL")

def require(cond, msg):
    if not cond:
        raise AssertionError(msg)

def vpath(name):
    return os.path.join(VERIFY, name)

def regenerate(lines):
    for project in ("main", "mod-cha", "mod-chb"):
        with tempfile.TemporaryDirectory(prefix="connector-check-") as d:
            out = os.path.join(d, "n.xml")
            subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                            "-o", out, os.path.join(BASE, project, project + ".kicad_sch")],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            t = ET.parse(out).getroot()
        comps = {c.get("ref"): c for c in t.iter("comp")}
        def connector(ref):
            require(ref in comps, f"{project}: missing connector {ref}")
            pins = {}
            for n in t.iter("net"):
                for x in n.findall("node"):
                    if x.get("ref") == ref:
                        name = n.get("name")
                        nc = name.startswith("unconnected-") and len(n.findall("node")) == 1
                        pins[x.get("pin")] = None if nc else name
            return dict(sorted(pins.items(), key=lambda kv: int(kv[0])))
        if project == "main":
            data = {ref: connector(ref) for ref in ("J2", "J3")}
            fn = "main-connectors.json"
        else:
            pins = connector("J1")
            c = comps["J1"]
            fields = {f.get("name"): f.text or "" for f in c.findall("./fields/field")}
            mapping = MAPS[project + " J1"]
            entries = {}
            for pin, net in pins.items():
                if net is None:
                    sig = "NC"
                else:
                    sig = mapping.get(net.split("/")[-1], "UNKNOWN")
                entries[pin] = {"signal": sig, "net": net}
            expected = dict(EXPECTED)
            if project == "mod-chb":
                expected["1"] = "NC"
            data = {"project": project, "revision": "r2", "connector": "J1",
                    "mpn": fields.get("MPN", ""), "footprint": c.findtext("footprint") or "",
                    "pins": entries,
                    "matches_spec": {p: e["signal"] for p, e in entries.items()} == expected}
            fn = project + "-connector.json"
        with open(vpath(fn), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
    lines.append("Regenerated connector JSON files from current schematic netlists.")

def generic(instance, pin, net):
    if net is None:
        require(instance == "mod-chb J1" and pin == "1", f"{instance} pin {pin}: unexpected NC")
        return "NC"
    leaf = net.split("/")[-1]
    require(leaf in MAPS[instance], f"{instance} pin {pin}: unmapped net {net!r}")
    return MAPS[instance][leaf]

def check(lines):
    def load(fn):
        with open(vpath(fn), encoding="utf-8") as f:
            return json.load(f)
    main = load("main-connectors.json")
    require(set(main) == {"J2", "J3"}, f"Unexpected main connectors: {list(main)}")
    raw = {"main J2": main["J2"], "main J3": main["J3"]}
    for project in ("mod-cha", "mod-chb"):
        data = load(project + "-connector.json")
        require(data.get("connector") == "J1", f"{project}: expected connector J1")
        raw[project + " J1"] = {p: e["net"] for p, e in data["pins"].items()}
    mapped = {}
    for inst, pins in raw.items():
        require(set(pins) == set(EXPECTED), f"{inst}: unexpected pin set {sorted(pins)}")
        mapped[inst] = {p: generic(inst, p, pins[p]) for p in EXPECTED}
    names = list(mapped)
    lines.append("")
    lines.append(" ".join([f"{'Pin':<5}"] + [f"{n:<15}" for n in names] + ["Result"]))
    errors = []
    for p in EXPECTED:
        row = [mapped[n][p] for n in names]
        bad = []
        for n in names:
            want = "NC" if n == "mod-chb J1" and p == "1" else EXPECTED[p]
            if mapped[n][p] != want or (want != "NC" and mapped[n][p] != mapped["main J2"][p]):
                bad.append(f"{n} pin {p}: got {mapped[n][p]} ({raw[n][p]}), expected {want}")
        errors.extend(bad)
        result = "FAIL" if bad else ("OK (allowed NC)" if p == "1" else "OK")
        lines.append(" ".join([f"{p:<5}"] + [f"{v:<15}" for v in row] + [result]))
    lines.append("")
    lines.append("Source nets:")
    for inst in names:
        lines.append(f"  {inst}: " + "; ".join(f"{p}={raw[inst][p] if raw[inst][p] is not None else 'NC'}" for p in EXPECTED))
    require(not errors, "\n".join(errors))
    lines.append("")
    lines.append("PASS: all four connectors are identical pin by pin and match module-interface.md; "
                 "the only exception is mod-chb J1 pin 1 (VPACK), which is NC.")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-json", action="store_true")
    args = ap.parse_args()
    lines = ["REG r2 module connector consistency check"]
    code = 0
    try:
        if not args.from_json:
            regenerate(lines)
        check(lines)
    except Exception as e:
        code = 1
        lines.append(f"FAIL: {type(e).__name__}: {e}")
    text = "\n".join(lines) + "\n"
    os.makedirs(VERIFY, exist_ok=True)
    with open(vpath("connector-check.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text, end="")
    return code

if __name__ == "__main__":
    sys.exit(main())
