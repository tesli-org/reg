#!/usr/bin/env python3
"""Clean KiCad 9 schematic S-expression builder with standard library symbol embedding."""

import os
import re
import uuid
import math

KICAD_SYM_DIR = "/usr/share/kicad/symbols"


def uid():
    return str(uuid.uuid4())


def snap(v):
    return round(round(float(v) / 1.27) * 1.27, 4)

def fmt(v):
    """Format coordinate cleanly (snap to 0.01mm)."""
    v = round(float(v), 4)
    if abs(v) < 1e-6:
        v = 0.0
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return s if s else "0"


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def extract_raw_symbol(lib_path, sym_name):
    with open(lib_path, "r", encoding="utf-8") as f:
        text = f.read()
    start_pat = f'\t(symbol "{sym_name}"'
    idx = text.find(start_pat)
    if idx == -1:
        start_pat = f'  (symbol "{sym_name}"'
        idx = text.find(start_pat)
    if idx == -1:
        raise KeyError(f"Symbol {sym_name} not found in {lib_path}")
    # Start at the '('
    idx = text.index("(", idx)
    depth = 0
    in_str = False
    esc_ch = False
    for i in range(idx, len(text)):
        c = text[i]
        if esc_ch:
            esc_ch = False
            continue
        if c == "\\" and in_str:
            esc_ch = True
            continue
        if c == '"':
            in_str = not in_str
            continue
        if not in_str:
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    return text[idx : i + 1]
    raise ValueError(f"Unclosed symbol {sym_name} in {lib_path}")


def extract_top_children(sexpr_str):
    """Return list of top-level child S-expressions inside outer (...)."""
    assert sexpr_str.startswith("(") and sexpr_str.endswith(")")
    children = []
    i = 1
    n = len(sexpr_str) - 1
    while i < n:
        while i < n and sexpr_str[i] in " \t\r\n":
            i += 1
        if i >= n:
            break
        if sexpr_str[i] == "(":
            start = i
            depth = 0
            in_str = False
            esc_ch = False
            while i < n:
                c = sexpr_str[i]
                if esc_ch:
                    esc_ch = False
                elif c == "\\" and in_str:
                    esc_ch = True
                elif c == '"':
                    in_str = not in_str
                elif not in_str:
                    if c == "(":
                        depth += 1
                    elif c == ")":
                        depth -= 1
                        if depth == 0:
                            i += 1
                            break
                i += 1
            children.append(sexpr_str[start:i])
        elif sexpr_str[i] == '"':
            start = i
            i += 1
            esc_ch = False
            while i < n:
                c = sexpr_str[i]
                if esc_ch:
                    esc_ch = False
                elif c == "\\":
                    esc_ch = True
                elif c == '"':
                    i += 1
                    break
                i += 1
            children.append(sexpr_str[start:i])
        else:
            start = i
            while i < n and sexpr_str[i] not in " \t\r\n()":
                i += 1
            children.append(sexpr_str[start:i])
    return children


def load_flattened_symbol(lib_name, sym_name, custom_lib_paths=None):
    """Load symbol from KiCad standard lib or custom lib, flattening any (extends ...),
    and return (embedded_sexpr, pins_dict) where pins_dict maps pin_number -> (x, y, name, ptype).
    """
    if custom_lib_paths and lib_name in custom_lib_paths:
        lib_path = custom_lib_paths[lib_name]
    else:
        lib_path = os.path.join(KICAD_SYM_DIR, f"{lib_name}.kicad_sym")

    raw = extract_raw_symbol(lib_path, sym_name)
    children = extract_top_children(raw)
    # children[0] == 'symbol', children[1] == '"sym_name"'
    ext_parent = None
    for ch in children[2:]:
        if ch.startswith("(extends "):
            m = re.match(r'\(extends\s+"([^"]+)"\)', ch)
            if m:
                ext_parent = m.group(1)
            break

    if ext_parent:
        parent_raw = extract_raw_symbol(lib_path, ext_parent)
        p_children = extract_top_children(parent_raw)
        # Merge: child properties override parent properties of same name;
        # inherit parent flags (pin_numbers, pin_names, power, in_bom, on_board) and sub-symbols
        child_props = {}
        child_other = []
        for ch in children[2:]:
            if ch.startswith("(extends "):
                continue
            if ch.startswith("(property "):
                pm = re.match(r'\(property\s+"([^"]+)"', ch)
                if pm:
                    child_props[pm.group(1)] = ch
            else:
                child_other.append(ch)

        merged = [f'symbol "{lib_name}:{sym_name}"']
        seen_props = set()
        for ch in p_children[2:]:
            if ch.startswith("(property "):
                pm = re.match(r'\(property\s+"([^"]+)"', ch)
                pname = pm.group(1) if pm else ""
                if pname in child_props:
                    merged.append(child_props[pname])
                else:
                    merged.append(ch)
                seen_props.add(pname)
            elif ch.startswith("(symbol "):
                # Rename sub-symbol prefix from ext_parent to sym_name
                renamed = ch.replace(f'(symbol "{ext_parent}_', f'(symbol "{sym_name}_', 1)
                merged.append(renamed)
            else:
                merged.append(ch)
        for pname, ch in child_props.items():
            if pname not in seen_props:
                merged.append(ch)
        for ch in child_other:
            if ch.startswith("(symbol "):
                merged.append(ch)
        embedded = "(" + "\n\t\t".join(merged) + ")"
    else:
        # Just rename top symbol from "sym_name" to "lib_name:sym_name"
        embedded = raw.replace(f'(symbol "{sym_name}"', f'(symbol "{lib_name}:{sym_name}"', 1)

    # Extract pins from embedded
    pins = {}
    for m in re.finditer(
        r'\(pin\s+(\S+)\s+\S+\s+\(at\s+([\-0-9.]+)\s+([\-0-9.]+)(?:\s+([\-0-9.]+))?\).*?\(name\s+"([^"]+)".*?\(number\s+"([^"]+)"',
        embedded,
        re.S,
    ):
        ptype, px, py, pang, pname, pnum = m.groups()
        pins[pnum] = (float(px), float(py), pname, ptype)
    return embedded, pins


def pin_world_pos(sx, sy, angle, mirror, px, py):
    """Convert symbol-local pin (px, py) to KiCad schematic sheet coordinates (wx, wy)."""
    x, y = float(px), float(py)
    if mirror == "x":
        y = -y
    elif mirror == "y":
        x = -x
    a = int(angle) % 360
    if a == 0:
        rx, ry = x, y
    elif a == 90:
        rx, ry = -y, x
    elif a == 180:
        rx, ry = -x, -y
    elif a == 270:
        rx, ry = y, -x
    else:
        rad = math.radians(a)
        rx = x * math.cos(rad) - y * math.sin(rad)
        ry = x * math.sin(rad) + y * math.cos(rad)
    return round(sx + rx, 4), round(sy - ry, 4)


class Sheet:
    def __init__(self, filename, title, sheet_uuid, root_uuid, page_num, project_name="reg-v1", custom_lib_paths=None, is_root=False, paper="A3"):
        self.filename = filename
        self.title = title
        self.sheet_uuid = sheet_uuid
        self.root_uuid = root_uuid
        self.page_num = page_num
        self.project_name = project_name
        self.custom_lib_paths = custom_lib_paths or {}
        self.is_root = is_root
        self.paper = paper
        self.lib_symbols = {}  # lib_id -> sexpr
        self.sym_pins = {}     # lib_id -> pins dict
        self.elements = []
        self.wires = []
        self.junctions = []
        self.anchor_pts = []
        self.pwr_counter = 1
        self.placed_pins = {}  # (ref, pin_num) -> (wx, wy)
        self.subsheets = []

    def _ensure_lib(self, lib_id):
        if lib_id not in self.lib_symbols:
            lib_name, sym_name = lib_id.split(":", 1)
            sexpr, pins = load_flattened_symbol(lib_name, sym_name, self.custom_lib_paths)
            self.lib_symbols[lib_id] = sexpr
            self.sym_pins[lib_id] = pins

    def _inst_path(self):
        if self.is_root:
            return f"/{self.root_uuid}"
        return f"/{self.root_uuid}/{self.sheet_uuid}"

    def add_sym(
        self,
        lib_id,
        ref,
        value,
        x,
        y,
        angle=0,
        mirror=None,
        footprint="",
        mpn="",
        datasheet="",
        dnp=False,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        hide_val=False,
        hide_ref=False,
        in_bom=True,
        field_angle=0,
    ):
        self._ensure_lib(lib_id)
        pins = self.sym_pins[lib_id]
        u = uid()
        mir_str = f" (mirror {mirror})" if mirror else ""
        x, y = snap(x), snap(y)
        ref_x, ref_y = x + ref_offset[0], y + ref_offset[1]
        val_x, val_y = x + val_offset[0], y + val_offset[1]
        ref_hide = " (hide yes)" if hide_ref else ""
        val_hide = " (hide yes)" if hide_val else ""
        dnp_str = "yes" if dnp else "no"
        bom_str = "yes" if (in_bom and not dnp) else "no"

        pin_lines = "\n".join([f'\t\t(pin "{pnum}" (uuid "{uid()}"))' for pnum in sorted(pins.keys())])
        mpn_prop = ""
        if mpn:
            mpn_prop = f'\n\t\t(property "MPN" "{esc(mpn)}" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))'

        s = f'''\t(symbol
\t\t(lib_id "{esc(lib_id)}")
\t\t(at {fmt(x)} {fmt(y)} {angle}){mir_str}
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom {bom_str})
\t\t(on_board yes)
\t\t(dnp {dnp_str})
\t\t(uuid "{u}")
\t\t(property "Reference" "{esc(ref)}" (at {fmt(ref_x)} {fmt(ref_y)} {field_angle}) (effects (font (size 1.27 1.27)){ref_hide}))
\t\t(property "Value" "{esc(value)}" (at {fmt(val_x)} {fmt(val_y)} {field_angle}) (effects (font (size 1.27 1.27)){val_hide}))
\t\t(property "Footprint" "{esc(footprint)}" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Datasheet" "{esc(datasheet)}" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))){mpn_prop}
{pin_lines}
\t\t(instances
\t\t\t(project "{esc(self.project_name)}"
\t\t\t\t(path "{self._inst_path()}"
\t\t\t\t\t(reference "{esc(ref)}")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)'''
        self.elements.append(s)

        pin_map = {}
        for pnum, (px, py, pname, ptype) in pins.items():
            wx, wy = pin_world_pos(x, y, angle, mirror, px, py)
            pin_map[pnum] = (wx, wy)
            pin_map[pname] = (wx, wy)
            self.placed_pins[(ref, pnum)] = (wx, wy)
            self.anchor_pts.append((wx, wy))
        return pin_map

    def add_pwr(self, sym_name, x, y, angle=0):
        """Place a power symbol (e.g. 'GND', '+3V3', '+BATT', 'PWR_FLAG') from power library."""
        lib_id = f"power:{sym_name}"
        ref = f"#PWR{self.page_num:02d}{self.pwr_counter:02d}"
        if sym_name == "PWR_FLAG":
            ref = f"#FLG{self.page_num:02d}{self.pwr_counter:02d}"
        self.pwr_counter += 1
        val_off = (0, 3.81) if sym_name in ("GND", "GNDA", "GNDD", "Earth") else (0, -3.81)
        return self.add_sym(
            lib_id, ref, sym_name, x, y, angle=angle,
            ref_offset=(0, 0), val_offset=val_off,
            hide_ref=True, hide_val=(sym_name == "GND"), in_bom=False
        )

    def wire(self, x1, y1, x2, y2):
        x1, y1, x2, y2 = snap(x1), snap(y1), snap(x2), snap(y2)
        if abs(x1 - x2) < 1e-4 and abs(y1 - y2) < 1e-4:
            return
        self.wires.append((x1, y1, x2, y2))
        self.anchor_pts.append((x1, y1))
        self.anchor_pts.append((x2, y2))

    def wire_pts(self, pts):
        for i in range(len(pts) - 1):
            self.wire(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])

    def junc(self, x, y):
        x, y = snap(x), snap(y)
        self.junctions.append((x, y))
        self.anchor_pts.append((x, y))

    def nc(self, x, y):
        x, y = snap(x), snap(y)
        self.elements.append(f'\t(no_connect (at {fmt(x)} {fmt(y)}) (uuid "{uid()}"))')

    def label(self, text, x, y, angle=0, justify="left"):
        x, y = snap(x), snap(y)
        self.anchor_pts.append((x, y))
        self.elements.append(
            f'\t(label "{esc(text)}" (at {fmt(x)} {fmt(y)} {angle}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {justify} bottom)) (uuid "{uid()}"))'
        )

    def glabel(self, text, x, y, shape="bidirectional", angle=0, justify="left"):
        self.elements.append(
            f'\t(global_label "{esc(text)}" (shape {shape}) (at {fmt(x)} {fmt(y)} {angle}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {justify})) (uuid "{uid()}"))'
        )

    def hlabel(self, text, x, y, shape="bidirectional", angle=0, justify="left"):
        x, y = snap(x), snap(y)
        self.anchor_pts.append((x, y))
        self.elements.append(
            f'\t(hierarchical_label "{esc(text)}" (shape {shape}) (at {fmt(x)} {fmt(y)} {angle}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {justify})) (uuid "{uid()}"))'
        )

    def text(self, content, x, y, size=1.524, bold=False, justify="left"):
        b = " (bold yes)" if bold else ""
        j = "" if justify == "center" else f" (justify {justify})"
        self.elements.append(
            f'\t(text "{esc(content)}" (exclude_from_sim no) (at {fmt(x)} {fmt(y)} 0) (effects (font (size {fmt(size)} {fmt(size)}){b}){j}) (uuid "{uid()}"))'
        )

    def rect(self, x1, y1, x2, y2, width=0.25, style="dash", color=(0, 80, 160, 1)):
        r, g, b, a = color
        self.elements.append(
            f'\t(rectangle (start {fmt(x1)} {fmt(y1)}) (end {fmt(x2)} {fmt(y2)}) (stroke (width {fmt(width)}) (type {style}) (color {r} {g} {b} {a})) (fill (type none)) (uuid "{uid()}"))'
        )

    def add_sheet_box(self, name, filename, sheet_uuid, page_num, x, y, w, h, pins):
        """Add hierarchical sheet box on root sheet.
        pins: list of (pin_name, shape, side ('left'|'right'), y_offset_from_top)
        Returns dict of pin_name -> (wx, wy).
        """
        pin_strs = []
        pin_coords = {}
        x, y, w, h = snap(x), snap(y), snap(w), snap(h)
        for pname, shape, side, yoff in pins:
            yoff = snap(yoff)
            if side == "left":
                px, py, ang, just = x, y + yoff, 180, "left"
            else:
                px, py, ang, just = x + w, y + yoff, 0, "right"
            pin_coords[pname] = (px, py)
            pin_strs.append(
                f'\t\t(pin "{esc(pname)}" {shape} (at {fmt(px)} {fmt(py)} {ang}) (effects (font (size 1.27 1.27)) (justify {just})) (uuid "{uid()}"))'
            )
        pins_block = "\n".join(pin_strs)
        s = f'''\t(sheet
\t\t(at {fmt(x)} {fmt(y)})
\t\t(size {fmt(w)} {fmt(h)})
\t\t(fields_autoplaced yes)
\t\t(stroke (width 0.3) (type solid))
\t\t(fill (color 245 248 255 1.0))
\t\t(uuid "{sheet_uuid}")
\t\t(property "Sheetname" "{esc(name)}" (at {fmt(x)} {fmt(y - 1.5)} 0) (effects (font (size 1.778 1.778) (bold yes)) (justify left bottom)))
\t\t(property "Sheetfile" "{esc(filename)}" (at {fmt(x)} {fmt(y + h + 1.5)} 0) (effects (font (size 1.27 1.27)) (justify left top)))
{pins_block}
\t\t(instances
\t\t\t(project "{esc(self.project_name)}"
\t\t\t\t(path "/{self.root_uuid}"
\t\t\t\t\t(page "{page_num}")
\t\t\t\t)
\t\t\t)
\t\t)
\t)'''
        self.elements.append(s)
        return pin_coords

    def render(self):
        libs_str = "\n\t\t".join(self.lib_symbols.values())
        # Split all orthogonal wires at any interior anchor point (junctions, pins, labels, T-intersections)
        split_wires = []
        pts = set((round(px, 3), round(py, 3)) for px, py in self.anchor_pts)
        for x1, y1, x2, y2 in self.wires:
            if abs(y1 - y2) < 1e-3:
                lo, hi = min(x1, x2), max(x1, x2)
                cuts = sorted(set([lo, hi] + [px for px, py in pts if abs(py - y1) < 1e-3 and lo + 1e-3 < px < hi - 1e-3]))
                for a, b in zip(cuts, cuts[1:]):
                    split_wires.append((a, y1, b, y1))
            elif abs(x1 - x2) < 1e-3:
                lo, hi = min(y1, y2), max(y1, y2)
                cuts = sorted(set([lo, hi] + [py for px, py in pts if abs(px - x1) < 1e-3 and lo + 1e-3 < py < hi - 1e-3]))
                for a, b in zip(cuts, cuts[1:]):
                    split_wires.append((x1, a, x1, b))
            else:
                split_wires.append((x1, y1, x2, y2))
        wire_strs = [
            f'\t(wire (pts (xy {fmt(a)} {fmt(b)}) (xy {fmt(c)} {fmt(d)})) (stroke (width 0) (type default)) (uuid "{uid()}"))'
            for a, b, c, d in set((round(a,3), round(b,3), round(c,3), round(d,3)) for a, b, c, d in split_wires)
        ]
        junc_strs = [
            f'\t(junction (at {fmt(jx)} {fmt(jy)}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))'
            for jx, jy in set((round(jx,3), round(jy,3)) for jx, jy in self.junctions)
        ]
        elems_str = "\n".join(self.elements + wire_strs + junc_strs)
        sheet_inst = f'''\t(sheet_instances
\t\t(path "/"
\t\t\t(page "{self.page_num}")
\t\t)
\t)''' if self.is_root else ""
        return f'''(kicad_sch
\t(version 20250114)
\t(generator "eeschema")
\t(generator_version "9.0")
\t(uuid "{self.sheet_uuid}")
\t(paper "{self.paper}")
\t(title_block
\t\t(title "{esc(self.title)}")
\t\t(date "2026-12-28")
\t\t(rev "r1b")
\t\t(company "PEAR Replication REG v1 — Open Hardware")
\t\t(comment 1 "Three identical units | Dual isolated quantum noise channels | Single Makita 18V LXT input")
\t\t(comment 2 "Spec: /workspace/bohm/reg-v1-spec.md | Schematic only (r1b: single Makita 18V LXT power)")
\t)
\t(lib_symbols
\t\t{libs_str}
\t)
{elems_str}
{sheet_inst}
)
'''
