#!/usr/bin/env python3
"""REG r2 main board: module slots A and B (Adam Tech BHR-12-VUA), bus pull-ups, RNG_OUT pull-downs."""

import os
from kicad_gen import Sheet
from sheets_common import *

MODULES_UUID = "20000000-0000-4000-8000-000000000009"
FP_IDC12 = "Connector_IDC:IDC-Header_2x06_P2.54mm_Vertical"
FP_R0402 = "Resistor_SMD:R_0402_1005Metric"


def conn_pin(c, n):
    return c[str(n)]


def draw_slot(sh, ref, slot, x, y, sig):
    """sig: dict pin -> (net, kind) kind in pwr/gnd/label."""
    c = sh.add_sym("Connector_Generic:Conn_02x06_Odd_Even", ref, "BHR-12-VUA SLOT %s" % slot, x, y,
                   footprint=FP_IDC12, mpn="BHR-12-VUA", ref_offset=(1.27, -10.16), val_offset=(1.27, 11.43))
    for n in range(1, 13):
        px, py = conn_pin(c, n)
        net, kind = sig[n]
        left = n % 2 == 1
        ex = px - 12.7 if left else px + 12.7
        sh.wire(px, py, ex, py)
        if left:
            sh.label(net, ex, py, justify="right")
        else:
            sh.label(net, ex, py)
    return c


def pull(sh, ref, val, net, x, y, up=True, mpn="RC0402FR-074K7L"):
    r = sh.add_sym("Device:R", ref, val, x, y, footprint=FP_R0402, mpn=mpn,
                   ref_offset=(2.8, -1.4), val_offset=(2.8, 1.4))
    # vertical resistor: pin 1 top, pin 2 bottom
    top = min([r["1"], r["2"]], key=lambda p: p[1])
    bot = max([r["1"], r["2"]], key=lambda p: p[1])
    if up:
        sh.wire(top[0], top[1], top[0], top[1] - 3.81)
        sh.add_pwr("+3V3", top[0], top[1] - 3.81)
        sh.wire(bot[0], bot[1], bot[0], bot[1] + 5.08)
        sh.label(net, bot[0], bot[1] + 5.08, angle=270, justify="right")
    else:
        sh.wire(bot[0], bot[1], bot[0], bot[1] + 3.81)
        sh.add_pwr("GND", bot[0], bot[1] + 3.81)
        sh.wire(top[0], top[1], top[0], top[1] - 5.08)
        sh.label(net, top[0], top[1] - 5.08, angle=90, justify="left")
    return r


def build_modules_main():
    sh = Sheet("modules.kicad_sch", "REG r2 Main - Module Slots A and B (standardized 2x6 connector)",
               MODULES_UUID, UUIDS["root"], page_num=6, custom_lib_paths=CUSTOM_LIBS, paper="A3")

    sh.rect(15, 15, 405, 150)
    sh.text("1. MODULE SLOTS: ADAM TECH BHR-12-VUA 2x6 SHROUDED, KEYED IDC HEADER (IDENTICAL PINOUT ON BOTH SLOTS)", 18, 20, size=1.5, bold=True)

    slot_a = {
        1: ("+VSW", "pwr"), 2: ("GND", "gnd"),
        3: ("+5V", "pwr"), 4: ("GND", "gnd"),
        5: ("+3V3", "pwr"), 6: ("GND", "gnd"),
        7: ("RNG_A", "label"), 8: ("GND", "gnd"),
        9: ("CH_EN_A", "label"), 10: ("I2C0_SDA", "label"),
        11: ("I2C0_SCL", "label"), 12: ("GND", "gnd"),
    }
    slot_b = {
        1: ("+VSW", "pwr"), 2: ("GND", "gnd"),
        3: ("+5V", "pwr"), 4: ("GND", "gnd"),
        5: ("+3V3", "pwr"), 6: ("GND", "gnd"),
        7: ("RNG_B", "label"), 8: ("GND", "gnd"),
        9: ("CH_EN_B", "label"), 10: ("I2C1_SDA", "label"),
        11: ("I2C1_SCL", "label"), 12: ("GND", "gnd"),
    }
    draw_slot(sh, "J2", "A", 80, 70, slot_a)
    draw_slot(sh, "J3", "B", 200, 70, slot_b)

    for k, rail in enumerate(["+VSW", "+5V", "+3V3", "GND"]):
        x = 30.48 + k * 25.4
        if rail == "GND":
            sh.wire(x, 38.1, x, 41.91)
            sh.add_pwr(rail, x, 41.91)
        else:
            sh.wire(x, 35.56, x, 38.1)
            sh.add_pwr(rail, x, 35.56)
        sh.wire(x, 38.1, x + 7.62, 38.1)
        sh.label(rail, x + 7.62, 38.1)

    rows = [
        ("Pin", "Signal", "Slot A net", "Slot B net"),
        ("1", "VPACK", "+VSW", "+VSW"),
        ("2", "GND", "GND", "GND"),
        ("3", "+5V", "+5V", "+5V"),
        ("4", "GND", "GND", "GND"),
        ("5", "+3V3", "+3V3", "+3V3"),
        ("6", "GND", "GND", "GND"),
        ("7", "RNG_OUT", "RNG_A (GPIO2)", "RNG_B (GPIO3)"),
        ("8", "GND", "GND", "GND"),
        ("9", "CH_EN", "CH_EN_A (GPIO8)", "CH_EN_B (GPIO9)"),
        ("10", "SDA", "I2C0_SDA (GPIO4)", "I2C1_SDA (GPIO6)"),
        ("11", "SCL", "I2C0_SCL (GPIO5)", "I2C1_SCL (GPIO7)"),
        ("12", "GND", "GND", "GND"),
    ]
    for i, row in enumerate(rows):
        for x, cell in zip((268, 280, 302, 345), row):
            sh.text(cell, x, 40 + i * 4, size=1.2, bold=(i == 0))

    sh.text("Cable: Adam Tech FCS-12-SG IDC socket at each end, 12-way 1.27 mm ribbon.\n"
            "Ribbon length 300 mm recommended, 500 mm maximum.\n"
            "Pin 1 = VPACK (+VSW, 15-21 V). A Channel B module leaves pin 1 unconnected.\n"
            "Odd pins on the left row, even pins on the right row; pin 7 (RNG_OUT) is opposite pin 8 (GND).",
            18, 112, size=1.15)

    # hierarchical connections to MCU (labels only; root ties them by name)
    hy = 128
    hx = 150
    for i, (nm, shape) in enumerate([("RNG_A", "output"), ("RNG_B", "output"), ("CH_EN_A", "input"), ("CH_EN_B", "input"),
                                     ("I2C0_SDA", "bidirectional"), ("I2C0_SCL", "bidirectional"),
                                     ("I2C1_SDA", "bidirectional"), ("I2C1_SCL", "bidirectional")]):
        x = hx + i * 30.48
        sh.wire(x, hy, x + 7.62, hy)
        sh.hlabel(nm, x + 7.62, hy, shape=shape, angle=0, justify="left")
        sh.label(nm, x, hy, justify="right")

    sh.rect(15, 158, 405, 275)
    sh.text("2. BUS PULL-UPS (MAIN BOARD ONLY) AND RNG_OUT PULL-DOWNS", 18, 163, size=1.5, bold=True)

    groups = [
        ("I2C1 (slot B) 4.7k to +3V3", [("R90", "4.7k", "I2C1_SDA", True), ("R91", "4.7k", "I2C1_SCL", True)]),
        ("RNG_OUT 100k pull-down to GND", [("R94", "100k", "RNG_A", False), ("R95", "100k", "RNG_B", False)]),
    ]
    gx = 40
    for title, parts in groups:
        sh.text(title, gx - 10, 178, size=1.2, bold=True)
        for k, (ref, val, net, up) in enumerate(parts):
            pull(sh, ref, val, net, gx + k * 25.4, 200, up=up,
                 mpn="RC0402FR-074K7L" if up else "RC0402FR-07100KL")
        gx += 120

    sh.text("I2C0 pull-ups R22/R23 (4.7k) are on the MCU sheet.\n"
            "Modules carry no I2C pull-ups.\n"
            "RNG_OUT pull-downs: a disabled or absent module (TLV3501 output high-Z in shutdown) reads low.\n"
            "Firmware must still treat a disabled channel as invalid.\n"
            "CH_EN has no main-board pull; each module pulls CH_EN down with 100k, so a module is off by default.",
            40, 232, size=1.15)

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print("Generated", sh.filename)


if __name__ == "__main__":
    build_modules_main()
