#!/usr/bin/env python3
"""Sheet 2 (r1b): single Makita 18V LXT input and switched bulk capacitance."""

import os
from kicad_gen import Sheet
from sheets_common import *

FP_FUSE = "Fuse:Fuse_1206_3216Metric"
FP_TVS = "Diode_SMD:D_SMA"
FP_CONN = "TerminalBlock:TerminalBlock_bornier-2_P5.08mm"


def stub(sh, pt, name, direction="right", length=5.08, kind="label", shape="bidirectional"):
    x, y = pt
    if direction == "right":
        ex, ey = x + length, y
    elif direction == "left":
        ex, ey = x - length, y
    elif direction == "up":
        ex, ey = x, y - length
    else:
        ex, ey = x, y + length
    sh.wire(x, y, ex, ey)
    if kind == "label":
        sh.label(name, ex, ey, justify="right" if direction == "left" else "left")
    elif kind == "glabel":
        if direction == "left":
            sh.glabel(name, ex, ey, shape="bidirectional", angle=180, justify="right")
        else:
            sh.glabel(name, ex, ey, shape="bidirectional", angle=0, justify="left")
    elif kind == "hlabel":
        if direction == "left":
            sh.hlabel(name, ex, ey, shape=shape, angle=180, justify="right")
        else:
            sh.hlabel(name, ex, ey, shape=shape, angle=0, justify="left")
    elif kind == "pwr":
        sh.add_pwr(name, ex, ey)
    elif kind == "gnd":
        sh.add_pwr("GND", ex, ey)
    return (ex, ey)


def build_input(sh, s, rail, refs):
    """Connector, fuse, TVS, input cap, ADC divider. Returns x of the fused rail end."""
    P = "PACK"
    j = sh.add_sym("Connector_Generic:Conn_01x02", refs["J"], "MAKITA_LXT_18V", 28, rail + 1.27, angle=180,
                   footprint=FP_CONN, mpn="1715721", ref_offset=(0, -6.5), val_offset=(0, 8))
    top = j["1"] if j["1"][1] < j["2"][1] else j["2"]
    bot = j["2"] if top is j["1"] else j["1"]
    rail = top[1]

    f = sh.add_sym("Device:Fuse", refs["F"], "1A TIME-LAG", top[0] + 15.24, rail, angle=90,
                   footprint=FP_FUSE, mpn="CC12H1A-TR", ref_offset=(0, -3.81), val_offset=(0, 2.54), field_angle=90)
    fl = min([f["1"], f["2"]], key=lambda p: p[0])
    fr = max([f["1"], f["2"]], key=lambda p: p[0])
    sh.wire(top[0], rail, fl[0], rail)
    sh.label(P + "_POS", top[0] + 1.27, rail)
    x_end = fr[0] + 55.88
    sh.wire(fr[0], rail, x_end, rail)


    xt = fr[0] + 12.7
    tv = sh.add_sym("Device:D_TVS", refs["TVS"], "SMAJ24A", xt, rail + 11.43, angle=270,
                    footprint=FP_TVS, mpn="SMAJ24A", ref_offset=(5.5, -1.4), val_offset=(5.5, 1.4))
    tv_top = min([tv["1"], tv["2"]], key=lambda p: p[1])
    tv_bot = max([tv["1"], tv["2"]], key=lambda p: p[1])
    sh.wire(xt, rail, tv_top[0], tv_top[1])
    sh.junc(xt, rail)
    wire_to_gnd(sh, tv_bot, dy=5.08)

    xc = fr[0] + 27.94
    cc = sh.add_sym("Device:C", refs["CIN"], "2.2uF 50V", xc, rail + 11.43, footprint=FP_C1206,
                    mpn="CL31B225KBHNNNE", ref_offset=(3.6, -1.4), val_offset=(3.6, 1.4))
    sh.wire(xc, rail, cc["1"][0], cc["1"][1])
    sh.junc(xc, rail)
    wire_to_gnd(sh, cc["2"], dy=5.08)

    sh.wire(bot[0], bot[1], bot[0] + 6.35, bot[1])
    wire_to_gnd(sh, (bot[0] + 6.35, bot[1]), dy=5.08)

    # ADC divider from switched node, below the connector
    xa = 62
    ya = rail + 40.64
    rt = sh.add_sym("Device:R", refs["RT"], "1M 0.1%", xa, ya, footprint=FP_R0603, mpn="ERA-3AEB105V",
                    ref_offset=(3.4, -1.4), val_offset=(3.4, 1.4))
    stub(sh, rt["1"], "+VSW", "up", 5.08, kind="pwr")
    rb = sh.add_sym("Device:R", refs["RB"], "143k 0.1%", xa, ya + 17.78, footprint=FP_R0603, mpn="ERA-3AEB1433V",
                    ref_offset=(3.4, -1.4), val_offset=(3.4, 1.4))
    sh.wire(rt["2"][0], rt["2"][1], rb["1"][0], rb["1"][1])
    wire_to_gnd(sh, rb["2"], dy=3.81)
    mid = (rt["2"][1] + rb["1"][1]) / 2
    sh.wire(xa, mid, xa + 17.78, mid)
    sh.junc(xa, mid)
    cf = sh.add_sym("Device:C", refs["CF"], "100nF", xa + 8.89, mid + 8.89, footprint=FP_C0603,
                    mpn="CL10B104KB8NNNC", ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    sh.wire(xa + 8.89, mid, cf["1"][0], cf["1"][1])
    sh.junc(xa + 8.89, mid)
    wire_to_gnd(sh, cf["2"], dy=3.81)
    # clamp: cathode to +3V3 (top), anode to ADC node. LED/schottky angle 270 puts K on top? check later
    dk = sh.add_sym("Device:D_Schottky", refs["DCL"], "BAT54W", xa + 17.78, mid - 8.89, angle=270,
                    footprint="Diode_SMD:D_SOD-123", mpn="BAT54W-7-F", ref_offset=(5.2, -1.4), val_offset=(5.2, 1.4))
    lower = max([dk["1"], dk["2"]], key=lambda p: p[1])
    upper = min([dk["1"], dk["2"]], key=lambda p: p[1])
    sh.wire(xa + 17.78, mid, lower[0], lower[1])
    sh.junc(xa + 17.78, mid)
    wire_to_pwr(sh, "+3V3", upper, dy=-3.81)
    stub(sh, (xa + 17.78, mid), "PACK_ADC", "right", 10.16, kind="hlabel", shape="output")
    return x_end, rail


def build_power_in():
    sh = Sheet("power_in.kicad_sch", "REG v1b - Single Makita 18V LXT Input",
               UUIDS["power"], UUIDS["root"], page_num=2, custom_lib_paths=CUSTOM_LIBS, paper="A3")

    sh.text("1. SINGLE MAKITA 18 V LXT PACK INPUT (NO HOT-SWAP)", 15, 16, size=1.6, bold=True)

    xa_end, rail_a = build_input(sh, "", 38, dict(
        J="J1", F="F1", TVS="D6", CIN="C1", RT="R70", RB="R71", CF="C70", DCL="D7"))
    sh.glabel("PACK_FUSED", xa_end, rail_a, shape="bidirectional", angle=0, justify="left")

    sh.text(
        "Upper pin (symbol pin 2) = PACK+.\n"
        "Lower pin (symbol pin 1) = PACK-.\n"
        "2-pin wire-to-board terminal.\n"
        "Physical dock: third-party Makita\n"
        "LXT adapter/mount. No BMS comms\n"
        "pins are used. Charging is off-board.\n"
        "Fuse 1 A time-lag, 63 V DC. Eaton CC12H1A-TR. TVS SMAJ24A, standoff 24 V.\n"
        "The Makita dock is mechanically keyed,\n"
        "so a pack cannot be inserted reversed.\n"
        "Change packs with SW3 off.\n"
        "PACK_ADC: 1M/143k from +VSW;\n"
        "21 V -> 2.63 V.",
        15, 62, size=1.05,
    )

    sh.text("2. BULK CAPACITANCE AFTER MAIN SWITCH SW3 (+VSW)", 150, 60, size=1.6, bold=True)
    bx = 160.02
    by = 76.2
    sh.wire(bx, by, bx + 45.72, by)
    sh.add_pwr("+VSW", bx, by)
    for ref, xx in [("C7", bx + 15.24), ("C8", bx + 30.48)]:
        cb = sh.add_sym("Device:C", ref, "47uF 35V", xx, by + 11.43, footprint="Capacitor_SMD:C_1210_3225Metric",
                        mpn="EEE-FK1V470P", ref_offset=(3.6, -1.4), val_offset=(3.6, 1.4))
        sh.wire(xx, by, cb["1"][0], cb["1"][1])
        sh.junc(xx, by)
        wire_to_gnd(sh, cb["2"], dy=5.08)
    add_tp(sh, "TP1", "TP_VSW", (bx + 45.72, by), dy=-7.62)

    sh.text(
        "Power path: J1 -> F1 -> PACK_FUSED (D6 TVS, C1) -> SW3 -> R85 1 ohm inrush resistor -> +VSW.\n"
        "C7/C8 are polarized aluminum electrolytics: positive terminals to +VSW.\n"
        "R85 limits the inrush when SW3 closes into C7/C8 and the other input capacitors.\n"
        "Hardware UVLO is the MAX17501F EN divider on the power rails sheet.\n"
        "For storage, turn SW3 off or remove the pack.",
        150, 120, size=1.1,
    )

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print("Generated", sh.filename)


if __name__ == "__main__":
    build_power_in()
