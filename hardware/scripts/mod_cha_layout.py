#!/usr/bin/env python3
"""Cosmetic placement of symbol reference/value fields for mod-cha."""
import re
from kicad_gen import fmt

# Each field: (dx, dy, justification). None keeps the original placement.
OVERRIDES = {
    "TP1": ((2.0, -3.0, "left"), (2.0, -0.8, "left")),
    "TP2": ((0, -6.0, "center"), (0, -3.8, "center")),
    "R30": ((2.54, -1.27, "left"), (2.54, 1.27, "left")),
    "R31": ((2.54, -1.27, "left"), (2.54, 1.27, "left")),
    "R87": ((-2.54, -1.27, "right"), (-2.54, 1.27, "right")),
    "SH1": ((-9.0, -1.27, "right"), (-9.0, 1.27, "right")),
    "D3": ((3.0, -1.27, "left"), (3.0, 1.27, "left")),
    "Q1": ((6.35, -1.27, "left"), (6.35, 1.27, "left")),
    "U6": ((0, -8.0, "center"), (3.0, 10.0, "left")),
    "U7": ((0, -12.0, "center"), (3.0, 11.0, "left")),
    "U8": ((0, -13.0, "center"), (3.0, 10.0, "left")),
    "U9": ((3.0, -8.0, "left"), (3.0, 8.0, "left")),
    "U10": ((3.0, -8.0, "left"), (3.0, 8.0, "left")),
    "U11": ((3.0, -12.0, "left"), (5.0, 10.0, "left")),
    "U19": ((9.0, -5.08, "left"), (0, 16.0, "center")),
    "U20": ((3.0, -12.0, "left"), (3.0, 12.0, "left")),
}
FB = ((0, -4.2, "center"), (0, 4.5, "center"))
CAP_H = ((0, -4.0, "center"), (0, 4.0, "center"))
L = lambda d=2.54: ((-d, -1.27, "right"), (-d, 1.27, "right"))
R = lambda d=2.54: ((d, -1.27, "left"), (d, 1.27, "left"))
TP = lambda side=1: ((2.0*side, -3.0, "left" if side>0 else "right"), (2.0*side, -0.8, "left" if side>0 else "right"))
OVERRIDES.update({
    "FB2": FB, "FB3": FB, "FB6": FB,
    "C36": CAP_H, "C38": CAP_H, "C40": CAP_H, "C42": CAP_H,
    "TP2": TP(1),
    "R26": L(), "C28": L(),
    "R30": R(), "R31": R(), "C34": L(),
    "C33": L(),
    "U19": (R(10.16)[0], (-10.16, 13.0, "center")),
    "U11": ((-3.0 - 4.0, -10.0, "right"), (5.0, 10.0, "left")),
    "SH1": ((0, -5.8, "center"), (0, 17.5, "center")),
    "D3": ((2.54, -1.27, "left"), (-3.0, 4.5, "center")),
})

LEFT_FIELDS = {"C25", "C27", "R34", "R35", "R37", "C39", "R38", "R40", "C43",
               "R41", "RV1", "R42", "R45", "R86", "R87", "C37", "C41"}

def tidy_fields(sh):
    for i, e in enumerate(sh.elements):
        if not e.lstrip().startswith("(symbol\t") and not e.lstrip().startswith("(symbol\n"):
            continue
        lib = re.search(r'\(lib_id "([^"]+)"', e).group(1)
        at = re.search(r'\(at ([\-0-9.]+) ([\-0-9.]+) ([\-0-9.]+)\)', e)
        x, y, ang = map(float, at.groups())
        ref = re.search(r'\(property "Reference" "([^"]+)"', e).group(1)
        val = re.search(r'\(property "Value" "([^"]*)"', e).group(1)
        if ref.startswith("#"):
            continue
        pair = None
        fang = 0
        size = 1.27
        if lib in ("Device:R", "Device:C", "Device:FerriteBead", "Device:R_Potentiometer"):
            if int(ang) in (90, 270):
                fang = 90
                above = -3.05 if lib == "Device:FerriteBead" else -2.8
                below = 3.05 if lib == "Device:FerriteBead" else 2.8
                pair = ((0, above, "center"), (0, below, "center"))
                if len(val) > 6 and ref in ("R36", "R39"):
                    size = 1.0
            elif ref in LEFT_FIELDS:
                pair = ((-2.54, -1.27, "right"), (-2.54, 1.27, "right"))
            else:
                pair = ((2.54, -1.27, "left"), (2.54, 1.27, "left"))
        elif lib == "Connector:TestPoint":
            pair = ((2.0, -3.0, "left"), (2.0, -0.8, "left"))
        if ref in OVERRIDES:
            pair = OVERRIDES[ref]
        if pair is None:
            continue
        for name, (dx, dy, j) in zip(("Reference", "Value"), pair):
            eff = f"(font (size {fmt(size)} {fmt(size)}))"
            if j != "center":
                eff += f" (justify {j})"
            pat = r'\(property "' + name + r'" ("(?:[^"\\]|\\.)*") \(at [^)]+\) \(effects .*?\)\)'
            m = re.search(r'\(property "' + name + r'" ("[^"]*") \(at [^)]+\).*', e)
            if not m:
                raise RuntimeError((ref, name))
            line = f'(property "{name}" {m.group(1)} (at {fmt(x+dx)} {fmt(y+dy)} {fang}) (effects {eff}))'
            e = e[:m.start()] + line + e[m.end():]
        sh.elements[i] = e

OVERRIDES.update({
    "FB2": ((0, 4.0, "center"), (0, 6.2, "center")),
    "FB3": ((0, 4.0, "center"), (0, 6.2, "center")),
    "FB6": ((0, 4.0, "center"), (0, 6.2, "center")),
    "C28": ((0, 14.0, "center"), (0, 16.2, "center")),
    "C33": R(),
    "SH1": L(8.0),
    "D3": R(2.8),
    "U19": ((9.0, -5.08, "left"), (2.54, 13.0, "left")),
    "U11": ((-4.0, -12.0, "right"), (5.0, 10.0, "left")),
    "U20": ((-3.0, -12.0, "right"), (3.0, 12.0, "left")),
})

OVERRIDES.update({
    "FB2": ((0, 5.5, "center"), (0, 7.7, "center")),
    "FB3": ((0, 5.5, "center"), (0, 7.7, "center")),
    "FB6": ((0, 5.5, "center"), (0, 7.7, "center")),
    "R24": L(),
    "C28": ((0, -17.5, "center"), (0, -15.3, "center")),
    "C29": L(),
    "R26": ((-2.54, -1.27, "right"), (-2.54, 1.27, "right")),
})
OVERRIDES["C29"] = ((0, 14.0, "center"), (0, 16.2, "center"))
OVERRIDES["R26"] = R()

OVERRIDES["R26"] = L()
OVERRIDES["C29"] = R()

OVERRIDES["U8"] = ((0, -13.0, "center"), (3.0, 10.0, "left"))
OVERRIDES["U8"] = ((0, -13.0, "center"), (-12.0, 10.0, "left"))
OVERRIDES["R30"] = L()
OVERRIDES["U8"] = ((0, -13.0, "center"), (0, -10.5, "center"))
OVERRIDES["R30"] = R()

# Move the inverted +5V label for U7 EN to the left of its wire.
_tidy_fields = tidy_fields

def tidy_fields(sh):
    _tidy_fields(sh)
    for i, e in enumerate(sh.elements):
        if '(lib_id "power:+5V")' in e and '(property "Value" "+5V" (at 370.84 88.9 0)' in e:
            sh.elements[i] = e.replace('(property "Value" "+5V" (at 370.84 88.9 0)',
                                       '(property "Value" "+5V" (at 367.5 91.44 0)')
