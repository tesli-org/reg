#!/usr/bin/env python3
"""Helpers for the REG v2 Channel B module. Wraps the shared generator without editing it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re
from kicad_gen import Sheet, fmt

OUT_DIR = os.environ.get("REG_OUT_DIR", "/workspace/bohm/kicad/reg-v2/mod-chb")
CUSTOM_LIBS = {"reg-v1": os.path.join(OUT_DIR, "reg-v1.kicad_sym")}
ROOT_UUID = "20000000-0000-4000-8000-0000000000b0"

FP_R0402 = "Resistor_SMD:R_0402_1005Metric"
FP_C0402 = "Capacitor_SMD:C_0402_1005Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_FB0402 = "Inductor_SMD:L_0402_1005Metric"
FP_FILM = "Capacitor_THT:C_Rect_L7.3mm_W4.5mm_P5.00mm"
FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"
FP_SOT23_5 = "Package_TO_SOT_SMD:SOT-23-5"
FP_SOT23_6 = "Package_TO_SOT_SMD:SOT-23-6"
FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"
FP_POT = "Potentiometer_SMD:Potentiometer_Bourns_3224W_Vertical"

# Purchasing MPNs carried over from the r1b DigiKey order (0402 conversions)
MPN = {
    "100nF": "CL05B104KB54PNC",
    "1uF_in": "CL05A105KA5NQNC",
    "10nF": "CL05B103KB5NNNC",
    "2.2pF": "GRM1555C1H2R2CA01D",
    "10uF": "CL21A106KAYNNNE",
    "1uF_film": "B32529C0105J000",
    "FB": "BLM15PX601SN1D",
}


class ModSheet(Sheet):
    """Root sheet with the r2 title block."""
    def render(self):
        s = super().render()
        s = s.replace('(title "' + self.title.replace('"', '\\"') + '")', '(title "REG v2 Channel B module")', 1)
        s = s.replace('(rev "r1b")', '(rev "r2")', 1)
        s = s.replace('(date "2026-12-28")', '(date "2026-12-30")', 1)
        s = s.replace('(company "PEAR Replication REG v1 — Open Hardware")',
                      '(company "PEAR Replication REG v2 — Open Hardware")', 1)
        s = s.replace('(comment 1 "Three identical units | Dual isolated quantum noise channels | Single Makita 18V LXT input")',
                      '(comment 1 "Photodiode shot-noise module")', 1)
        s = s.replace('(comment 2 "Spec: /workspace/bohm/reg-v1-spec.md | Schematic only (r1b: single Makita 18V LXT power)")',
                      '(comment 2 "Interface: reg-v2/module-interface.md")', 1)
        return s


    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)

    def add_sym(self, *args, **kw):
        # Keep reference/value text horizontal on symbols rotated by 90 or 270 degrees.
        angle = kw.get("angle", args[5] if len(args) > 5 else 0)
        lib = args[0] if args else kw.get("lib_id")
        if angle in (90, 270) and lib in ("Device:R", "Device:C", "Device:FerriteBead"):
            kw["field_angle"] = 90
        lib_id = lib
        result = super().add_sym(*args, **kw)
        t = self.elements[-1]
        mx = re.search(r'\(at (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)', t)
        x, y = float(mx.group(1)), float(mx.group(2))

        def setfield(name, px, py, justify=None):
            nonlocal t
            pat = r'(\(property "' + name + r'" "(?:[^"\\]|\\.)*" \(at )(-?[\d.]+) (-?[\d.]+) (-?[\d.]+)(\) \(effects \(font \(size [^\n]*?\)\) )(\(justify [^)]*\))?(\))'
            # Replace position and justification independently, line by line.
            lines = t.split('\n')
            for i, ln in enumerate(lines):
                if ln.lstrip().startswith('(property "' + name + '"'):
                    ln = re.sub(r'\(at (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)\)', f'(at {fmt(px)} {fmt(py)} ' + (r'\3' ) + ')', ln, count=1)
                    if justify:
                        ln = ln.replace('(effects (font (size 1.27 1.27))', '(effects (font (size 1.27 1.27)) (justify ' + justify + ')')
                    lines[i] = ln
            t = '\n'.join(lines)

        ref = args[1] if len(args)>1 else kw.get('ref')
        if lib_id in ('Device:R','Device:C') and angle == 0:
            ro = kw.get('ref_offset', (0,-3.81))
            if ro[0] < 0:
                setfield('Reference', x-1.8, y-1.1, 'right')
                setfield('Value', x-1.8, y+1.1, 'right')
            else:
                setfield('Reference', x+1.8, y-1.1, 'left')
                setfield('Value', x+1.8, y+1.1, 'left')
        elif lib_id in ('Device:R','Device:C','Device:FerriteBead') and angle in (90,270):
            setfield('Reference', x, y-(3.2 if lib_id!='Device:FerriteBead' else 3.8))
            setfield('Value', x, y-6.0 if lib_id=='Device:FerriteBead' else y+3.2)
        elif lib_id == 'Connector:TestPoint':
            setfield('Reference', x+1.6, y-4.2, 'left')
            setfield('Value', x+1.6, y-2.2, 'left')
        self.elements[-1] = t
        return result

    def begin(self, dx=0.0, dy=0.0):
        self._mark = (len(self.elements), len(self.wires), len(self.junctions), len(self.anchor_pts), dx, dy, dict(self.placed_pins))

    def end(self):
        e, w, j, a, dx, dy, old = self._mark
        if not dx and not dy:
            return
        def sub_at(m):
            return f"({m.group(1)} {fmt(float(m.group(2)) + dx)} {fmt(float(m.group(3)) + dy)}"
        for i in range(e, len(self.elements)):
            t = self.elements[i]
            parts = re.split(r'("(?:[^"\\]|\\.)*")', t)
            for k in range(0, len(parts), 2):
                parts[k] = re.sub(r"\((at|start|end) (-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)", sub_at, parts[k])
            self.elements[i] = "".join(parts)
        for i in range(w, len(self.wires)):
            x1, y1, x2, y2 = self.wires[i]
            self.wires[i] = (x1+dx, y1+dy, x2+dx, y2+dy)
        for lst, st in ((self.junctions, j), (self.anchor_pts, a)):
            for i in range(st, len(lst)):
                x, y = lst[i]
                lst[i] = (x+dx, y+dy)
        for k, v in self.placed_pins.items():
            if k not in old:
                self.placed_pins[k] = (v[0]+dx, v[1]+dy)


def gnd(sh, pt, dy=5.08):
    x, y = pt
    sh.wire(x, y, x, y + dy)
    sh.add_pwr("GND", x, y + dy)


def pwr(sh, name, pt, dy=-5.08):
    x, y = pt
    sh.wire(x, y, x, y + dy)
    sh.add_pwr(name, x, y + dy)


def lab(sh, name, pt, side="right", dx=5.08):
    x, y = pt
    if side == "right":
        sh.wire(x, y, x + dx, y)
        sh.label(name, x + dx, y, angle=0, justify="left")
    elif side == "left":
        sh.wire(x, y, x - dx, y)
        sh.label(name, x - dx, y, angle=0, justify="right")
    elif side == "up":
        sh.wire(x, y, x, y - dx)
        sh.label(name, x, y - dx, angle=90, justify="left")
    else:
        sh.wire(x, y, x, y + dx)
        sh.label(name, x, y + dx, angle=270, justify="right")


def tp(sh, ref, val, pt, dy=-7.62):
    x, y = pt
    sh.wire(x, y, x, y + dy)
    sh.add_sym("Connector:TestPoint", ref, val, x, y + dy, footprint=FP_TP, mpn="5015",
               ref_offset=(0, -3.5), val_offset=(0, -1.5))


def cap_v(sh, ref, val, x, y, top_net=None, mpn="", fp=FP_C0402, ro=(-6.0, -1.5), vo=(-6.0, 1.5)):
    """Vertical capacitor; top pin wired up to a power symbol/label if top_net given, bottom to GND."""
    p = sh.add_sym("Device:C", ref, val, x, y, footprint=fp, mpn=mpn, ref_offset=ro, val_offset=vo)
    gnd(sh, p["2"], dy=3.81)
    return p
