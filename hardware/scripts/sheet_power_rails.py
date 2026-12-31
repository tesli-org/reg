#!/usr/bin/env python3
"""Sheet 3 (r1b): main switch, MAX17501F 5 V buck, LP5907-3.3, chassis star tie."""

import os
from kicad_gen import Sheet
from sheets_common import *

RAILS_UUID = "10000000-0000-4000-8000-000000000008"
FP_MAX17501 = "Package_DFN_QFN:TDFN-10-1EP_3x2mm_P0.5mm_EP1.75x2mm"


def build_power_rails():
    sh = Sheet("power_rails.kicad_sch", "REG v1b - Main Switch, 5 V Buck, 3V3 LDO, Chassis",
               RAILS_UUID, UUIDS["root"], page_num=3, custom_lib_paths=CUSTOM_LIBS, paper="A3")

    sh.rect(15, 15, 400, 175)
    sh.text("1. MAIN SWITCH, MAX17501F 5.0 V BUCK (600 kHz FORCED PWM), LP5907-3.3", 18, 20, size=1.6, bold=True)

    rail = 48.26
    sh.wire(25.4, rail, 70, rail)
    sh.glabel("PACK_FUSED", 60.96, rail, shape="bidirectional", angle=0, justify="left")

    sw = sh.add_sym("Switch:SW_SPST", "SW3", "MAIN_PWR", 82.55, rail,
                    footprint="Connector_Wire:SolderWire-0.5sqmm_1x02_P4.6mm_D0.9mm_OD2.3mm",
                    mpn="100SP1T1B1M2QEH", ref_offset=(0, -5), val_offset=(0, 5))
    left = min([sw["1"], sw["2"]], key=lambda p: p[0])
    right = max([sw["1"], sw["2"]], key=lambda p: p[0])
    sh.wire(70, rail, left[0], rail)
    # Inrush-limiting resistor ahead of all switched capacitance.
    ri = sh.add_sym("Device:R", "R85", "1R 0.75W", 104.14, rail, angle=90,
                    footprint="Resistor_SMD:R_1206_3216Metric", mpn="CRCW12061R00FKEAHP",
                    ref_offset=(0, -2.54), val_offset=(0, 2.54), field_angle=90)
    rl = min([ri["1"], ri["2"]], key=lambda p: p[0])
    rr = max([ri["1"], ri["2"]], key=lambda p: p[0])
    sh.wire(right[0], rail, rl[0], rail)
    sh.label("SW3_OUT", right[0] + 1.27, rail)
    sh.wire(rr[0], rail, 175.26, rail)
    sh.label("+VSW", 120, rail)
    sh.add_pwr("+VSW", 132.08, rail - 7.62)
    sh.wire(132.08, rail, 132.08, rail - 7.62)
    sh.junc(132.08, rail)
    sh.label("+VSW", 142.24, rail)
    sh.add_pwr("PWR_FLAG", 142.24, rail - 5.08)
    sh.wire(142.24, rail, 142.24, rail - 5.08)
    sh.junc(142.24, rail)

    # buck input caps
    for ref, xx in [("C74", 156), ("C75", 168)]:
        ci = sh.add_sym("Device:C", ref, "4.7uF 50V", xx, rail + 12.7, footprint=FP_C1206,
                        mpn="CL31B475KBHNNNE", ref_offset=(3.4, -1.4), val_offset=(3.4, 1.4))
        sh.wire(xx, rail, ci["1"][0], ci["1"][1])
        sh.junc(xx, rail)
        wire_to_gnd(sh, ci["2"], dy=3.81)

    ub = sh.add_sym("Regulator_Switching:MAX17501FxTB", "U23", "MAX17501F 5V PWM", 210.82, rail + 20.32,
                    footprint=FP_MAX17501, mpn="MAX17501FATP+", ref_offset=(0, -14), val_offset=(0, 15))
    # VIN
    sh.wire(150, rail, 150, ub["2"][1])
    sh.wire(150, ub["2"][1], ub["2"][0], ub["2"][1])
    sh.junc(150, rail)
    # EN
    sh.wire(ub["3"][0], ub["3"][1], ub["3"][0] - 7.62, ub["3"][1])
    sh.label("UVLO_EN", ub["3"][0] - 7.62, ub["3"][1], justify="right")

    # grounds: PGND pin 1, GND pins 9 and 11
    wire_to_gnd(sh, ub["1"], dy=5.08)
    if ub["9"] != ub["1"]:
        wire_to_gnd(sh, ub["9"], dy=5.08)

    sh.nc(*ub["7"])
    sh.nc(*ub["8"])

    # SS
    ss = sh.add_sym("Device:C", "C81", "33nF", ub["6"][0] - 10.16, ub["6"][1] + 8.89, footprint=FP_C0603,
                    mpn="CL10B333KB8NNNC", ref_offset=(-6.5, -1.4), val_offset=(-6.5, 1.4))
    sh.wire(ub["6"][0], ub["6"][1], ss["1"][0], ub["6"][1])
    sh.wire(ss["1"][0], ub["6"][1], ss["1"][0], ss["1"][1])
    wire_to_gnd(sh, ss["2"], dy=3.81)

    # VCC cap
    vcc = sh.add_sym("Device:C", "C72", "2.2uF", ub["4"][0] + 8.89, ub["4"][1] + 8.89, footprint=FP_C0603,
                     mpn="CL10A225KP8NNNC", ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    sh.wire(ub["4"][0], ub["4"][1], vcc["1"][0], ub["4"][1])
    sh.wire(vcc["1"][0], ub["4"][1], vcc["1"][0], vcc["1"][1])
    wire_to_gnd(sh, vcc["2"], dy=3.81)

    # LX to inductor to +5V
    lx = ub["10"]
    ind = sh.add_sym("Device:L", "L1", "22uH", lx[0] + 16.51, lx[1], angle=90,
                     footprint="Inductor_SMD:L_Coilcraft_XFL4020", mpn="XFL4020-223MEC",
                     ref_offset=(0, -3.6), val_offset=(0, 3.6))
    il = min([ind["1"], ind["2"]], key=lambda p: p[0])
    ir = max([ind["1"], ind["2"]], key=lambda p: p[0])
    sh.wire(lx[0], lx[1], il[0], il[1])
    out_end = ir[0] + 45.72
    sh.wire(ir[0], ir[1], out_end, ir[1])

    fb = ub["5"]
    # FB must join the inductor OUTPUT, to the right of L1.
    fb_tie = ir[0] + 6.35
    sh.wire(fb[0], fb[1], fb_tie, fb[1])
    sh.wire(fb_tie, fb[1], fb_tie, ir[1])
    sh.junc(fb_tie, ir[1])

    for ref, xx in [("C73", ir[0] + 12.7), ("C76", ir[0] + 25.4)]:
        co = sh.add_sym("Device:C", ref, "22uF 10V", xx, ir[1] + 12.7, footprint=FP_C0805,
                        mpn="CL21A226MAQNNNE", ref_offset=(3.4, -1.4), val_offset=(3.4, 1.4))
        sh.wire(xx, ir[1], co["1"][0], co["1"][1])
        sh.junc(xx, ir[1])
        wire_to_gnd(sh, co["2"], dy=3.81)

    sh.add_pwr("+5V", out_end, ir[1] - 7.62)
    sh.add_pwr("PWR_FLAG", out_end - 7.62, ir[1] - 5.08)
    sh.wire(out_end - 7.62, ir[1], out_end - 7.62, ir[1] - 5.08)
    sh.junc(out_end - 7.62, ir[1])
    sh.wire(out_end, ir[1], out_end, ir[1] - 7.62)
    add_tp(sh, "TP2", "TP_5V", (ir[0] + 19.05, ir[1]), dy=-7.62)
    sh.junc(ir[0] + 19.05, ir[1])

    # EN divider
    xe = 120.65
    ye = 109.22
    rtop = sh.add_sym("Device:R", "R82", "1M 1%", xe, ye, footprint=FP_R0603, mpn="RC0603FR-071ML",
                      ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    sh.wire(xe, rtop["1"][1], xe, rtop["1"][1] - 5.08)
    sh.add_pwr("+VSW", xe, rtop["1"][1] - 5.08)
    rbot = sh.add_sym("Device:R", "R83", "82.5k 1%", xe, ye + 17.78, footprint=FP_R0603, mpn="RC0603FR-0782K5L",
                      ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    sh.wire(rtop["2"][0], rtop["2"][1], rbot["1"][0], rbot["1"][1])
    wire_to_gnd(sh, rbot["2"], dy=3.81)
    mid = (rtop["2"][1] + rbot["1"][1]) / 2
    sh.wire(xe, mid, xe + 7.62, mid)
    sh.label("UVLO_EN", xe + 7.62, mid)
    sh.junc(xe, mid)

    # LP5907-3.3 from +5V. Output is power_out; do not also place PWR_FLAG on +3V3.
    ul = sh.add_sym("Regulator_Linear:LP5907MFX-3.3", "U24", "LP5907MFX-3.3", 340.36, rail + 15.24,
                    footprint=FP_SOT23_5, mpn="LP5907MFX-3.3/NOPB", ref_offset=(0, -10), val_offset=(0, 11))
    sh.wire(ul["1"][0], ul["1"][1], ul["1"][0] - 10.16, ul["1"][1])
    sh.add_pwr("+5V", ul["1"][0] - 10.16, ul["1"][1])
    sh.wire(ul["1"][0] - 5.08, ul["1"][1], ul["1"][0] - 5.08, ul["3"][1])
    sh.wire(ul["1"][0] - 5.08, ul["3"][1], ul["3"][0], ul["3"][1])
    sh.junc(ul["1"][0] - 5.08, ul["1"][1])
    wire_to_gnd(sh, ul["2"], dy=5.08)
    sh.nc(*ul["4"])
    sh.wire(ul["5"][0], ul["5"][1], ul["5"][0] + 24.13, ul["5"][1])
    co = sh.add_sym("Device:C", "C77", "10uF", ul["5"][0] + 12.7, ul["5"][1] + 10.16, footprint=FP_C0805,
                    mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    sh.wire(ul["5"][0] + 12.7, ul["5"][1], co["1"][0], co["1"][1])
    sh.junc(ul["5"][0] + 12.7, ul["5"][1])
    wire_to_gnd(sh, co["2"], dy=3.81)
    sh.add_pwr("+3V3", ul["5"][0] + 24.13, ul["5"][1] - 7.62)
    sh.wire(ul["5"][0] + 24.13, ul["5"][1], ul["5"][0] + 24.13, ul["5"][1] - 7.62)
    ci = sh.add_sym("Device:C", "C78", "1uF", ul["1"][0] - 16.51, ul["1"][1] + 12.7, footprint=FP_C0603,
                    mpn="CL10A105KB8NNNC", ref_offset=(-5.5, -1.4), val_offset=(-5.5, 1.4))
    sh.wire(ci["1"][0], ci["1"][1], ci["1"][0], ci["1"][1] - 5.08)
    sh.add_pwr("+5V", ci["1"][0], ci["1"][1] - 5.08)
    wire_to_gnd(sh, ci["2"], dy=3.81)
    add_tp(sh, "TP13", "TP_3V3", (ul["5"][0] + 6.35, ul["5"][1]), dy=-7.62)
    sh.junc(ul["5"][0] + 6.35, ul["5"][1])

    sh.text(
        "MAX17501F: VIN 4.5-60 V, abs max 70 V, fixed 5.0 V, forced-PWM 600 kHz.\n"
        "600 kHz is fixed, so the spur is predictable. It sits inside the ~4 MHz analog band;\n"
        "the LP5907 LDOs (82 dB PSRR at 1 kHz) and ferrite beads post-filter the rails.\n"
        "UVLO divider R82/R83 1M/82.5k: off at 14.89 V falling, on at 15.98 V rising (nominal).\n"
        "U7 TPS7A4101 EN (Channel A) is enabled by +5V, so it also shuts off under UVLO; R84 discharges +5V.\n"
        "+5V feeds LP5907-3.3 (digital) and the three LP5907-2.8 analog LDOs (VIN max 5.5 V).\n"
        "R85 1 ohm, 0.75 W: limits switch-on inrush into all +VSW capacitance. Normal drop about 37-62 mV.\n"
        "SW3: E-Switch 100SP1T1B1M2QEH panel toggle, 5 A, 28 V DC. Wire center terminal to PACK_FUSED\n"
        "and one outer terminal to SW3_OUT (R85); insulate the unused outer terminal.",
        18, 140, size=1.1,
    )

    # chassis
    sh.rect(15, 185, 250, 275)
    sh.text("2. METAL ENCLOSURE CHASSIS GROUND & STAR GROUND TIE", 18, 190, size=1.5, bold=True)
    mh_xs = [35.56, 55.88, 76.2, 96.52]
    for i, mx in enumerate(mh_xs, 1):
        mh = sh.add_sym("Mechanical:MountingHole_Pad", "MH%d" % i, "M3_CHASSIS_%d" % i, mx, 205.74,
                        footprint="MountingHole:MountingHole_3.2mm_M3_Pad_Via", mpn="MECHANICAL",
                        ref_offset=(0, -4.5), val_offset=(0, 5.5), in_bom=False)
        sh.wire(mh["1"][0], mh["1"][1], mh["1"][0], 220.98)
    sh.wire(35.56, 220.98, 150, 220.98)
    for mx in mh_xs[1:]:
        sh.junc(mx, 220.98)
    sh.label("CHASSIS_GND", 110, 220.98)
    sh.add_pwr("PWR_FLAG", 124.46, 220.98 - 3.81)
    sh.wire(124.46, 220.98, 124.46, 220.98 - 3.81)
    sh.junc(124.46, 220.98)
    wire_to_hlabel(sh, "CHASSIS_GND", (150, 220.98), side="right", shape="passive", dx=10.16)

    r10 = sh.add_sym("Device:R", "R10", "1M", 55.88, 240.03, footprint="Resistor_SMD:R_1206_3216Metric",
                     mpn="RC1206FR-071ML", ref_offset=(3.5, -1.5), val_offset=(3.5, 1.5))
    c9 = sh.add_sym("Device:C", "C9", "10nF 1kV", 76.2, 240.03, footprint=FP_C1206,
                    mpn="C1206C103KDRACTU", ref_offset=(3.5, -1.5), val_offset=(3.5, 1.5))
    r11 = sh.add_sym("Device:R", "R11", "0R (STAR)", 96.52, 240.03, footprint=FP_R0603,
                     mpn="RC0603JR-070RL", ref_offset=(3.5, -1.5), val_offset=(3.5, 1.5))
    for rx, sym_p in [(55.88, r10), (76.2, c9), (96.52, r11)]:
        sh.wire(rx, 220.98, sym_p["1"][0], sym_p["1"][1])
        sh.junc(rx, 220.98)
        wire_to_gnd(sh, sym_p["2"], dy=7.62)

    sh.text(
        "GROUNDING (Spec §3.6):\n"
        "- Metal enclosure = CHASSIS_GND via MH1-MH4.\n"
        "- Single-point star bond to circuit GND via R11 (0R)\n"
        "  or R10||C9 (1M || 10nF RF tie).\n"
        "- Channel shield cans stay on local analog grounds.",
        120, 236, size=1.1,
    )

    sh.add_pwr("PWR_FLAG", 300, 250)
    sh.add_pwr("GND", 300, 255.08)
    sh.wire(300, 250, 300, 255.08)

    sh.label("+VSW", 156.21, 52.07)
    sh.label("+VSW", 167.64, 52.07)
    sh.label("BUCK_SS", 187.96, 76.2)
    sh.label("BUCK_SS", 193.04, ub["6"][1])
    sh.label("BUCK_VCC", 232.41, 76.2)
    sh.label("BUCK_VCC", 227.33, ub["4"][1])
    sh.label("BUCK_LX", 226.06, lx[1])
    sh.label("BUCK_LX", 233.68, lx[1])
    sh.label("+5V", ir[0] + 6.35, fb[1])

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print("Generated", sh.filename)


if __name__ == "__main__":
    build_power_rails()
