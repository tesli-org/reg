#!/usr/bin/env python3
"""Compare two KiCad XML netlists: component attributes and pin connectivity."""
import sys, re
import xml.etree.ElementTree as ET

def load(path):
    t = ET.parse(path).getroot()
    comps = {}
    for c in t.iter("comp"):
        lib = c.find("libsource")
        d = {
            "value": c.findtext("value") or "",
            "footprint": c.findtext("footprint") or "",
            "lib": (lib.get("lib", "") + ":" + lib.get("part", "")) if lib is not None else "",
        }
        for f in c.findall("./fields/field"):
            d["field:" + f.get("name")] = f.text or ""
        for p in c.findall("property"):
            if p.get("name") in ("dnp", "exclude_from_bom", "MPN"):
                d["property:" + p.get("name")] = p.get("value") or ""
        comps[c.get("ref")] = d
    pins, groups = {}, set()
    for n in t.iter("net"):
        nodes = sorted((x.get("ref"), x.get("pin")) for x in n.findall("node"))
        for ref, pin in nodes:
            pins[ref + "." + pin] = n.get("name")
        groups.add(tuple(nodes))
    return comps, pins, groups

def compare(a, b):
    ca, pa, ga = load(a)
    cb, pb, gb = load(b)
    diffs = []
    for r in sorted(set(ca) | set(cb)):
        if r not in ca or r not in cb:
            diffs.append((r, "component", "present" if r in ca else "missing", "present" if r in cb else "missing"))
            continue
        for k in sorted(set(ca[r]) | set(cb[r])):
            if ca[r].get(k) != cb[r].get(k):
                diffs.append((r, k, ca[r].get(k), cb[r].get(k)))
    netdiffs = [k for k in sorted(set(pa) | set(pb)) if pa.get(k) != pb.get(k)]
    return diffs, netdiffs, ga == gb

if __name__ == "__main__":
    diffs, netdiffs, same = compare(sys.argv[1], sys.argv[2])
    print("Baseline:", sys.argv[1])
    print("Current:", sys.argv[2])
    for d in diffs:
        print("Component difference: %s %s: %r -> %r" % d)
    pa, pb = load(sys.argv[1])[1], load(sys.argv[2])[1]
    for k in netdiffs:
        print("Net difference:", k, pa.get(k), "->", pb.get(k))
    print("Pin connectivity and net names:", "identical" if not netdiffs and same else "DIFFERENT")
    unexpected = [d for d in diffs if d[0] != "R87"]
    if unexpected or netdiffs or not same:
        print("FAIL: unexpected differences")
        sys.exit(1)
    print("OK: connectivity unchanged; component differences limited to R87")
