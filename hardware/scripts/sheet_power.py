#!/usr/bin/env python3
"""Sheet 2 (r1a): Dual Makita 18V LXT hot-swap input.
Per pack: connector, fuse, bidirectional TVS, NTC inrush limiter,
LTC4365 + back-to-back N-FETs (reverse polarity, UVLO 15.0 V with hysteresis, OV ~24 V),
LM74700-Q1 ideal diode. Then ideal-diode OR bus, main switch, MAX17501F 5 V forced-PWM buck,
LP5907-3.3, per-pack ADC sensing, active-pack detect, chassis ground."""

import os
from kicad_gen import Sheet
from sheets_common import *

FP_LTC4365 = "Package_TO_SOT_SMD:TSOT-23-8"
FP_LM74700 = "Package_TO_SOT_SMD:SOT-23-6"
FP_MAX17501 = "Package_DFN_QFN:TDFN-10-1EP_3x2mm_P0.5mm_EP1.75x2mm"
FP_TL331 = "Package_TO_SOT_SMD:SOT-23-5"
FP_FET = "Package_SO:PowerPAK_SO-8_Single"
FP_FUSE = "Fuse:Fuse_1206_3216Metric"
FP_TVS = "Diode_SMD:D_SMA"
FP_NTC = "Resistor_SMD:R_1206_3216Metric"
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
        just = "right" if direction == "left" else "left"
        sh.label(name, ex, ey, justify=just)
    elif kind == "hlabel":
        if direction == "left":
            sh.hlabel(name, ex, ey, shape=shape, angle=180, justify="right")
        else:
            sh.hlabel(name, ex, ey, shape=shape, angle=0, justify="left")
    elif kind == "pwr":
        sh.add_pwr(name, ex, ey)
    return (ex, ey)


def build_pack(sh, s, y0, r):
    P = "PACK" + s
    sh.rect(12, y0, 580, y0 + 112)
    sh.text(
        "%d. MAKITA LXT PACK %s: CONNECTOR -> FUSE -> TVS -> NTC -> LTC4365 + BACK-TO-BACK N-FETs "
        "(REVERSE / UVLO 15.0 V / OV 24 V) -> LM74700-Q1 IDEAL DIODE" % (1 if s == "A" else 2, s),
        15, y0 + 5, size=1.5, bold=True,
    )

    # Connector, pins face right. Pin 1 is the upper pin.
    j = sh.add_sym("Connector_Generic:Conn_01x02", r["J"], "MAKITA_LXT_" + s, 30, y0 + 34, angle=180,
                   footprint=FP_CONN, mpn="1715721", ref_offset=(0, -7), val_offset=(0, 8))
    p_top = j["1"] if j["1"][1] < j["2"][1] else j["2"]
    p_bot = j["2"] if p_top is j["1"] else j["1"]
    rail = p_top[1]

    f = sh.add_sym("Device:Fuse", r["F"], "2A slow", p_top[0] + 14, rail, angle=90,
                   footprint=FP_FUSE, mpn="0466002.NR", ref_offset=(0, -3.6), val_offset=(0, 3.6))
    fl = min([f["1"], f["2"]], key=lambda p: p[0])
    fr = max([f["1"], f["2"]], key=lambda p: p[0])
    sh.wire(p_top[0], rail, fl[0], rail)
    x_end = fr[0] + 62
    sh.wire(fr[0], rail, x_end, rail)
    prot = P + "_FUSED"
    sh.label(prot, fr[0] + 2, rail)

    # TVS bidirectional so a reversed pack does not forward-conduct the TVS
    xt = fr[0] + 12
    tv = sh.add_sym("Device:D_TVS", r["TVS"], "SMAJ22CA", xt, rail + 12, angle=270,
                    footprint=FP_TVS, mpn="SMAJ22CA", ref_offset=(5.2, -1.5), val_offset=(5.2, 1.5))
    tv_top = min([tv["1"], tv["2"]], key=lambda p: p[1])
    tv_bot = max([tv["1"], tv["2"]], key=lambda p: p[1])
    sh.wire(xt, rail, tv_top[0], tv_top[1])
    sh.junc(xt, rail)
    wire_to_gnd(sh, tv_bot, dy=5.08)

    xc = fr[0] + 26
    cc = sh.add_sym("Device:C", r["CIN"], "2.2uF 50V", xc, rail + 12, footprint=FP_C1206,
                    mpn="CL31B225KBHNNNE", ref_offset=(3.4, -1.5), val_offset=(3.4, 1.5))
    sh.wire(xc, rail, cc["1"][0], cc["1"][1])
    sh.junc(xc, rail)
    wire_to_gnd(sh, cc["2"], dy=5.08)

    xn = fr[0] + 44
    nt = sh.add_sym("Device:Thermistor_NTC", r["NTC"], "10R NTC", xn, rail, angle=90,
                    footprint=FP_NTC, mpn="B57236S0100M000", ref_offset=(0, -3.6), val_offset=(0, 3.6))
    nl = min([nt["1"], nt["2"]], key=lambda p: p[0])
    nr = max([nt["1"], nt["2"]], key=lambda p: p[0])
    # rail already drawn through xn; NTC pins sit on the rail
    vin_net = P + "_IN"
    sh.label(vin_net, nr[0] + 1.5, rail)

    sh.wire(p_bot[0], p_bot[1], p_bot[0] + 6, p_bot[1])
    wire_to_gnd(sh, (p_bot[0] + 6, p_bot[1]), dy=5.08)
    sh.text(
        "Pin 1 = PACK+ , pin 2 = PACK-.\n"
        "2-pin wire-to-board / terminal.\n"
        "Physical dock: third-party Makita\n"
        "LXT battery adapter/mount.\n"
        "No BMS comms pins are used.\n"
        "Fuse 2 A slow-blow.\n"
        "TVS SMAJ22CA: standoff 22 V > 21 V,\n"
        "bidirectional for reverse plug.\n"
        "NTC 10 ohm limits hot-plug inrush.",
        15, y0 + 52, size=1.1,
    )

    # LTC4365. Place so Vin pin is on the rail.
    # Vin pin is 4.75 mm above symbol origin? We'll place and then align by moving wires.
    ux = x_end + 28
    u = sh.add_sym("Power_Management:LTC4365TS8", r["U4365"], "LTC4365ITS8", ux, rail + 5.08,
                   footprint=FP_LTC4365, mpn="LTC4365ITS8#TRMPBF", ref_offset=(0, -13), val_offset=(0, 13))
    # connect rail to Vin
    sh.wire(x_end, rail, u["1"][0], rail)
    sh.wire(u["1"][0], rail, u["1"][0], u["1"][1])
    wire_to_gnd(sh, u["4"], dy=5.08)
    stub(sh, u["5"], vin_net, "left", 5.08)  # SHDN high = enabled

    # FAULT open drain, pull up to 3V3. Low = fault/absent/UV/OV
    fx = u["6"][0] + 5.08
    sh.wire(u["6"][0], u["6"][1], fx, u["6"][1])
    rp = sh.add_sym("Device:R", r["RFLT"], "100k", fx, u["6"][1] - 8.89, footprint=FP_R0603,
                    mpn="RC0603FR-07100KL", ref_offset=(3.0, -1.4), val_offset=(3.0, 1.4))
    sh.wire(fx, u["6"][1], rp["2"][0], rp["2"][1])
    wire_to_pwr(sh, "+3V3", rp["1"], dy=-3.81)
    stub(sh, (fx, u["6"][1]), "PACK" + s + "_VALID", "right", 7.62, kind="hlabel", shape="output")
    sh.junc(fx, u["6"][1])

    # Divider below the controller: Rtop, UV tap, Rmid, OV tap, Rbot
    xd = x_end + 6
    sh.wire(x_end, rail, xd, rail)
    sh.junc(x_end, rail)
    y1 = rail + 24
    rtop = sh.add_sym("Device:R", r["RTOP"], "464k 0.1%", xd, y1, footprint=FP_R0603, mpn="ERA-3AEB4643V",
                      ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    sh.wire(xd, rail, xd, rtop["1"][1])
    rmid = sh.add_sym("Device:R", r["RMID"], "6.00k 0.1%", xd, y1 + 15.24, footprint=FP_R0603, mpn="ERA-3AEB6001V",
                      ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    rbot = sh.add_sym("Device:R", r["RBOT"], "10.0k 0.1%", xd, y1 + 30.48, footprint=FP_R0603, mpn="ERA-3AEB1002V",
                      ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    sh.wire(rtop["2"][0], rtop["2"][1], rmid["1"][0], rmid["1"][1])
    sh.wire(rmid["2"][0], rmid["2"][1], rbot["1"][0], rbot["1"][1])
    wire_to_gnd(sh, rbot["2"], dy=3.81)
    uv_y = (rtop["2"][1] + rmid["1"][1]) / 2
    ov_y = (rmid["2"][1] + rbot["1"][1]) / 2
    stub(sh, (xd, uv_y), P + "_UV", "left", 5.08)
    sh.junc(xd, uv_y)
    stub(sh, (xd, ov_y), P + "_OV", "left", 5.08)
    sh.junc(xd, ov_y)
    stub(sh, u["2"], P + "_UV", "left", 5.08)
    stub(sh, u["3"], P + "_OV", "left", 5.08)
    sh.text("UVLO 15.00 V falling, reconnect 15.75 V\nOV cutoff 24.0 V rising, recover 22.8 V\nDivider current ~31 uA at 15 V",
            xd + 8, y1 + 40, size=1.05)

    # Back-to-back FETs above the rail. Drain of left FET faces left.
    qy = rail - 15.24
    q1x = u["8"][0] + 24
    q1 = sh.add_sym("Transistor_FET:Q_NMOS_GDS", r["Q1"], "SiR626DP", q1x, qy, mirror="y",
                    footprint=FP_FET, mpn="SIR626DP-T1-GE3", ref_offset=(0, -8), val_offset=(0, 8.5))
    q2 = sh.add_sym("Transistor_FET:Q_NMOS_GDS", r["Q2"], "SiR626DP", q1x + 22.86, qy,
                    footprint=FP_FET, mpn="SIR626DP-T1-GE3", ref_offset=(0, -8), val_offset=(0, 8.5))
    # input up from rail to left drain
    d1 = q1["2"]
    sh.wire(x_end, rail, x_end, d1[1])
    sh.wire(x_end, d1[1], d1[0], d1[1])
    sh.junc(x_end, rail)
    # sources tied
    sh.wire(q1["3"][0], q1["3"][1], q2["3"][0], q2["3"][1])
    # gates tied
    sh.wire(q1["1"][0], q1["1"][1], q2["1"][0], q2["1"][1])
    gx = (q1["1"][0] + q2["1"][0]) / 2
    gy = q1["1"][1]
    sh.wire(u["8"][0], u["8"][1], u["8"][0], gy)
    sh.wire(u["8"][0], gy, gx, gy)
    sh.junc(gx, gy)
    # right drain down to rail = protected output
    d2 = q2["2"]
    xo = d2[0]
    sh.wire(xo, d2[1], xo, rail)
    sh.wire(xo, rail, xo + 16, rail)
    out_net = P + "_PROT"
    sh.label(out_net, xo + 2, rail)
    stub(sh, u["7"], out_net, "right", 5.08)

    # 1M pulldown on protected node so a cut-out pack does not float the ideal-diode anode
    rpd = sh.add_sym("Device:R", r["RPD"], "1M", xo + 8, rail + 12, footprint=FP_R0603, mpn="RC0603FR-071ML",
                     ref_offset=(3.0, -1.4), val_offset=(3.0, 1.4))
    sh.wire(xo + 8, rail, rpd["1"][0], rpd["1"][1])
    sh.junc(xo + 8, rail)
    wire_to_gnd(sh, rpd["2"], dy=3.81)

    # LM74700
    xu = xo + 40
    u7 = sh.add_sym("Power_Management:LM74700", r["U74700"], "LM74700QDBVRQ1", xu, rail + 16,
                    footprint=FP_LM74700, mpn="LM74700QDBVRQ1", ref_offset=(0, -20), val_offset=(0, 14))
    an = u7["6"]
    sh.wire(xo + 16, rail, an[0], rail)
    sh.wire(an[0], rail, an[0], an[1])
    sh.junc(an[0], rail)
    stub(sh, u7["3"], out_net, "left", 5.08)
    wire_to_gnd(sh, u7["2"], dy=4)
    vc = u7["1"]
    cap = sh.add_sym("Device:C", r["CVCAP"], "100nF 50V", vc[0] - 7.62, vc[1], angle=90, footprint=FP_C0603,
                     mpn="C1608X7R1H104K080AA", ref_offset=(0, -3.4), val_offset=(0, 3.4))
    cl = min([cap["1"], cap["2"]], key=lambda p: p[0])
    cr = max([cap["1"], cap["2"]], key=lambda p: p[0])
    sh.wire(vc[0], vc[1], cr[0], vc[1])
    stub(sh, (cl[0], vc[1]), out_net, "left", 5.08)

    # ideal-diode FET: mirrored, drain left = cathode/OR, source bottom tied to anode net
    qx = u7["5"][0]
    q3 = sh.add_sym("Transistor_FET:Q_NMOS_GDS", r["Q3"], "SiR626DP", qx + 2.54, rail - 15.24, mirror="y",
                    footprint=FP_FET, mpn="SIR626DP-T1-GE3", ref_offset=(0, -8), val_offset=(0, 8.5))
    # gate
    sh.wire(u7["5"][0], u7["5"][1], u7["5"][0], q3["1"][1])
    sh.wire(u7["5"][0], q3["1"][1], q3["1"][0], q3["1"][1])
    # source down to anode rail
    sh.wire(q3["3"][0], q3["3"][1], q3["3"][0], rail)
    sh.junc(q3["3"][0], rail)
    # drain is left-top for mirrored FET; route to OR
    dd = q3["2"]
    sh.wire(dd[0], dd[1], dd[0] - 6, dd[1])
    # hmm drain of mirrored is on the left, but cathode of controller is on the right.
    # Connect drain across the top to the right side past the FET, then down to rail.
    # We'll instead connect cathode pin up to a horizontal OR line at drain height.
    or_y = dd[1]
    cath = u7["4"]
    right_x = max(dd[0], q3["3"][0], cath[0]) + 16
    # draw from drain to the right, above the FET
    sh.wire(dd[0], or_y, right_x, or_y)
    sh.wire(cath[0], cath[1], cath[0], or_y)
    sh.junc(cath[0], or_y)
    sh.wire(right_x, or_y, right_x, rail)
    sh.wire(right_x, rail, right_x + 12, rail)
    sh.label(P + "_OR", right_x + 1, rail)
    stub(sh, (right_x + 12, rail), "VOR_BUS", "right", 5.08)

    # ADC divider from fused node
    xa = 150
    ya = y0 + 70
    rt = sh.add_sym("Device:R", r["RADCT"], "1M 0.1%", xa, ya, footprint=FP_R0603, mpn="ERA-3AEB105V",
                    ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    stub(sh, rt["1"], prot, "up", 5.08)
    rb = sh.add_sym("Device:R", r["RADCB"], "143k 0.1%", xa, ya + 17.78, footprint=FP_R0603, mpn="ERA-3AEB1433V",
                    ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
    sh.wire(rt["2"][0], rt["2"][1], rb["1"][0], rb["1"][1])
    wire_to_gnd(sh, rb["2"], dy=3.81)
    mid = (rt["2"][1] + rb["1"][1]) / 2
    sh.wire(xa, mid, xa + 16, mid)
    sh.junc(xa, mid)
    cf = sh.add_sym("Device:C", r["CADCF"], "100nF", xa + 8, mid + 8.89, footprint=FP_C0603, mpn="CL10B104KB8NNNC",
                    ref_offset=(3.0, -1.4), val_offset=(3.0, 1.4))
    sh.wire(xa + 8, mid, cf["1"][0], cf["1"][1])
    sh.junc(xa + 8, mid)
    wire_to_gnd(sh, cf["2"], dy=3.81)
    dk = sh.add_sym("Device:D_Schottky", r["DCL"], "BAT54W", xa + 16, mid - 8.89, angle=270,
                    footprint="Diode_SMD:D_SOD-123", mpn="BAT54W-7-F", ref_offset=(5.0, -1.4), val_offset=(5.0, 1.4))
    lower = max([dk["1"], dk["2"]], key=lambda p: p[1])
    upper = min([dk["1"], dk["2"]], key=lambda p: p[1])
    # angle 270: pin1 K should be top. We'll verify visually. Connect lower to ADC node, upper to +3V3.
    sh.wire(xa + 16, mid, lower[0], lower[1])
    sh.junc(xa + 16, mid)
    wire_to_pwr(sh, "+3V3", upper, dy=-3.81)
    stub(sh, (xa + 16, mid), "ADC_PACK" + s, "right", 10.16, kind="hlabel", shape="output")
    sh.text("ADC 1M/143k: 21 V -> 2.63 V, ~18 uA.\nBAT54W clamps ADC to +3V3.\nSensed before UVLO so a cut-out\npack is still measured.",
            xa + 28, ya - 2, size=1.05)


def build_power():
    sh = Sheet("power.kicad_sch", "REG v1a - Dual Makita 18V LXT Hot-Swap Input, 5V Buck, 3V3 LDO, Chassis",
               UUIDS["power"], UUIDS["root"], page_num=2, custom_lib_paths=CUSTOM_LIBS, paper="A2")

    build_pack(sh, "A", 12, dict(
        J="J1", F="F1", TVS="D6", CIN="C1", NTC="RT1", U4365="U1", RFLT="R80",
        RTOP="R70", RMID="R71", RBOT="R72", Q1="Q2", Q2="Q3", RPD="R86",
        U74700="U21", CVCAP="C2", Q3="Q4",
        RADCT="R76", RADCB="R77", CADCF="C3", DCL="D7"))
    build_pack(sh, "B", 128, dict(
        J="J2", F="F2", TVS="D8", CIN="C4", NTC="RT2", U4365="U2", RFLT="R81",
        RTOP="R73", RMID="R74", RBOT="R75", Q1="Q5", Q2="Q6", RPD="R87",
        U74700="U22", CVCAP="C5", Q3="Q7",
        RADCT="R78", RADCB="R79", CADCF="C6", DCL="D9"))

    yb = 246
    sh.rect(12, yb, 390, yb + 158)
    sh.text("3. IDEAL-DIODE OR BUS, MAIN SWITCH, 5 V BUCK (MAX17501F, 600 kHz FORCED PWM), +3V3 LDO",
            15, yb + 5, size=1.5, bold=True)

    rail = yb + 28
    stub(sh, (28, rail), "VOR_BUS", "left", 6)
    sh.wire(28, rail, 118, rail)
    sh.add_pwr("PWR_FLAG", 34, rail - 5.08)
    sh.wire(34, rail, 34, rail - 5.08)
    sh.junc(34, rail)
    for ref, xx in [("C7", 48), ("C8", 62)]:
        cb = sh.add_sym("Device:C", ref, "47uF 35V", xx, rail + 12, footprint="Capacitor_SMD:C_1210_3225Metric",
                        mpn="EEE-FK1V470P", ref_offset=(3.4, -1.4), val_offset=(3.4, 1.4))
        sh.wire(xx, rail, cb["1"][0], cb["1"][1])
        sh.junc(xx, rail)
        wire_to_gnd(sh, cb["2"], dy=3.81)
    add_tp(sh, "TP1", "TP_VOR", (76, rail), dy=-7.62)
    sh.junc(76, rail)

    sw = sh.add_sym("Switch:SW_SPST", "SW3", "MAIN_PWR", 130, rail,
                    footprint="Button_Switch_THT:SW_CuK_JS202011CQN_DPDT_Angled",
                    mpn="JS202011CQN", ref_offset=(0, -5), val_offset=(0, 5))
    sh.wire(118, rail, sw["1"][0], sw["1"][1])
    sh.wire(sw["2"][0], sw["2"][1], 176, rail)
    sh.label("+VSW", 150, rail)
    wire_to_pwr(sh, "+VSW", (158, rail), dy=-7.62)
    sh.junc(158, rail)
    sh.add_pwr("PWR_FLAG", 168, rail - 5.08)
    sh.wire(168, rail, 168, rail - 5.08)
    sh.junc(168, rail)

    ub = sh.add_sym("Regulator_Switching:MAX17501FxTB", "U23", "MAX17501F 5V PWM", 220, rail + 22,
                    footprint=FP_MAX17501, mpn="MAX17501FATP+", ref_offset=(0, -14), val_offset=(0, 14))
    stub(sh, ub["2"], "+VSW", "left", 7.62, kind="pwr")
    stub(sh, ub["3"], "BUCK_EN", "left", 6)
    wire_to_gnd(sh, ub["1"], dy=5.08)
    # PGND and GND pins may coincide; ground pin 9 as well if distinct
    if ub["9"] != ub["1"]:
        wire_to_gnd(sh, ub["9"], dy=5.08)
    sh.nc(*ub["7"])
    sh.nc(*ub["8"])

    ss = sh.add_sym("Device:C", "C70", "33nF", ub["6"][0] - 10, ub["6"][1] + 8, footprint=FP_C0603,
                    mpn="CL10B333KB8NNNC", ref_offset=(-6.5, -1.4), val_offset=(-6.5, 1.4))
    sh.wire(ub["6"][0], ub["6"][1], ss["1"][0], ub["6"][1])
    sh.wire(ss["1"][0], ub["6"][1], ss["1"][0], ss["1"][1])
    wire_to_gnd(sh, ss["2"], dy=3.81)

    vcc = sh.add_sym("Device:C", "C71", "2.2uF", ub["4"][0] + 8, ub["4"][1] + 8, footprint=FP_C0603,
                     mpn="CL10A225KP8NNNC", ref_offset=(3.0, -1.4), val_offset=(3.0, 1.4))
    sh.wire(ub["4"][0], ub["4"][1], vcc["1"][0], ub["4"][1])
    sh.wire(vcc["1"][0], ub["4"][1], vcc["1"][0], vcc["1"][1])
    wire_to_gnd(sh, vcc["2"], dy=3.81)

    lx = ub["10"]
    ind = sh.add_sym("Device:L", "L1", "22uH", lx[0] + 16, lx[1], angle=90,
                     footprint="Inductor_SMD:L_Coilcraft_XFL4020", mpn="XFL4020-223MEC",
                     ref_offset=(0, -3.6), val_offset=(0, 3.6))
    il = min([ind["1"], ind["2"]], key=lambda p: p[0])
    ir = max([ind["1"], ind["2"]], key=lambda p: p[0])
    sh.wire(lx[0], lx[1], il[0], il[1])
    out_end = ir[0] + 42
    sh.wire(ir[0], ir[1], out_end, ir[1])
    fb = ub["5"]
    sh.wire(fb[0], fb[1], fb[0] + 5.08, fb[1])
    sh.wire(fb[0] + 5.08, fb[1], fb[0] + 5.08, ir[1])
    sh.junc(fb[0] + 5.08, ir[1])
    for ref, xx in [("C72", ir[0] + 14), ("C73", ir[0] + 26)]:
        co = sh.add_sym("Device:C", ref, "22uF 10V", xx, ir[1] + 12, footprint=FP_C0805, mpn="CL21A226MAQNNNE",
                        ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
        sh.wire(xx, ir[1], co["1"][0], co["1"][1])
        sh.junc(xx, ir[1])
        wire_to_gnd(sh, co["2"], dy=3.81)
    wire_to_pwr(sh, "+5V", (out_end, ir[1]), dy=-7.62)
    sh.add_pwr("PWR_FLAG", out_end - 6, ir[1] - 5.08)
    sh.wire(out_end - 6, ir[1], out_end - 6, ir[1] - 5.08)
    sh.junc(out_end - 6, ir[1])
    add_tp(sh, "TP2", "TP_5V", (ir[0] + 20, ir[1]), dy=-7.62)
    sh.junc(ir[0] + 20, ir[1])

    for ref, xx in [("C74", 188), ("C75", 198)]:
        ci = sh.add_sym("Device:C", ref, "4.7uF 50V", xx, rail + 14, footprint=FP_C1206, mpn="CL31B475KBHNNNE",
                        ref_offset=(3.2, -1.4), val_offset=(3.2, 1.4))
        stub(sh, ci["1"], "+VSW", "up", 5.08, kind="pwr")
        wire_to_gnd(sh, ci["2"], dy=3.81)

    xe = 150
    ye = yb + 78
    rtop = sh.add_sym("Device:R", "R82", "1M", xe, ye, footprint=FP_R0603, mpn="RC0603FR-071ML",
                      ref_offset=(3.0, -1.4), val_offset=(3.0, 1.4))
    stub(sh, rtop["1"], "+VSW", "up", 5.08, kind="pwr")
    rbot = sh.add_sym("Device:R", "R83", "150k", xe, ye + 17.78, footprint=FP_R0603, mpn="RC0603FR-07150KL",
                      ref_offset=(3.0, -1.4), val_offset=(3.0, 1.4))
    sh.wire(rtop["2"][0], rtop["2"][1], rbot["1"][0], rbot["1"][1])
    wire_to_gnd(sh, rbot["2"], dy=3.81)
    mid = (rtop["2"][1] + rbot["1"][1]) / 2
    stub(sh, (xe, mid), "BUCK_EN", "right", 6)
    sh.junc(xe, mid)

    ul = sh.add_sym("Regulator_Linear:LP5907MFX-3.3", "U24", "LP5907MFX-3.3", 340, rail + 18,
                    footprint=FP_SOT23_5, mpn="LP5907MFX-3.3/NOPB", ref_offset=(0, -10), val_offset=(0, 11))
    stub(sh, ul["1"], "+5V", "left", 7.62, kind="pwr")
    sh.wire(ul["1"][0] - 3.81, ul["1"][1], ul["1"][0] - 3.81, ul["3"][1])
    sh.wire(ul["1"][0] - 3.81, ul["3"][1], ul["3"][0], ul["3"][1])
    sh.junc(ul["1"][0] - 3.81, ul["1"][1])
    wire_to_gnd(sh, ul["2"], dy=5.08)
    sh.nc(*ul["4"])
    sh.wire(ul["5"][0], ul["5"][1], ul["5"][0] + 22, ul["5"][1])
    co = sh.add_sym("Device:C", "C76", "10uF", ul["5"][0] + 12, ul["5"][1] + 10, footprint=FP_C0805,
                    mpn="CL21A106KAYNNNE", ref_offset=(3.0, -1.4), val_offset=(3.0, 1.4))
    sh.wire(ul["5"][0] + 12, ul["5"][1], co["1"][0], co["1"][1])
    sh.junc(ul["5"][0] + 12, ul["5"][1])
    wire_to_gnd(sh, co["2"], dy=3.81)
    wire_to_pwr(sh, "+3V3", (ul["5"][0] + 22, ul["5"][1]), dy=-7.62)
    sh.add_pwr("PWR_FLAG", ul["5"][0] + 18, ul["5"][1] - 5.08)
    sh.wire(ul["5"][0] + 18, ul["5"][1], ul["5"][0] + 18, ul["5"][1] - 5.08)
    sh.junc(ul["5"][0] + 18, ul["5"][1])
    ci = sh.add_sym("Device:C", "C77", "1uF", ul["1"][0] - 14, ul["1"][1] + 12, footprint=FP_C0603,
                    mpn="CL10A105KB8NNNC", ref_offset=(-5, -1.4), val_offset=(-5, 1.4))
    stub(sh, ci["1"], "+5V", "up", 3.81, kind="pwr")
    wire_to_gnd(sh, ci["2"], dy=3.81)

    sh.text(
        "MAX17501F: VIN abs max 70 V, fixed 5.0 V, forced-PWM 600 kHz.\n"
        "600 kHz is above the 1.59 Hz AC-coupling corner and inside the ~4 MHz analog band;\n"
        "LP5907 LDOs (82 dB PSRR at 1 kHz) and ferrites post-filter it. Spur is fixed, not PFM.\n"
        "EN divider 1M/150k starts the buck near 8.8 V, below the 15 V pack UVLO.\n"
        "+5V feeds LP5907-3.3 and the three LP5907-2.8 analog LDOs (LP5907 VIN max 5.5 V).\n"
        "Hold-up: 2 x 47 uF on the OR bus. With the other pack present, ideal-diode\n"
        "switchover is < 1 us and the bus only steps to the remaining pack voltage.",
        16, yb + 112, size=1.1,
    )

    # active detect
    sh.rect(398, yb, 580, yb + 158)
    sh.text("4. ACTIVE-PACK DETECT", 401, yb + 5, size=1.5, bold=True)
    for i, s in enumerate(["A", "B"]):
        yy = yb + 32 + i * 48
        uc = sh.add_sym("Comparator:TL331", "U25" if s == "A" else "U26", "TL331", 470, yy,
                        footprint=FP_TL331, mpn="TL331BIDBVR", ref_offset=(0, -11), val_offset=(0, 11))
        stub(sh, uc["3"], "PACK" + s + "_PROT", "left", 8)
        stub(sh, uc["1"], "PACK" + s + "_OR", "left", 8)
        stub(sh, uc["5"], "VOR_BUS", "up", 5.08)
        wire_to_gnd(sh, uc["2"], dy=5.08)
        ox = uc["4"][0] + 6
        sh.wire(uc["4"][0], uc["4"][1], ox, uc["4"][1])
        rpu = sh.add_sym("Device:R", "R84" if s == "A" else "R85", "100k", ox, uc["4"][1] - 8.89,
                         footprint=FP_R0603, mpn="RC0603FR-07100KL", ref_offset=(3.0, -1.4), val_offset=(3.0, 1.4))
        sh.wire(ox, uc["4"][1], rpu["2"][0], rpu["2"][1])
        wire_to_pwr(sh, "+3V3", rpu["1"], dy=-3.81)
        stub(sh, (ox, uc["4"][1]), "PACK" + s + "_ACTIVE", "right", 8, kind="hlabel", shape="output")
        sh.junc(ox, uc["4"][1])
    sh.text(
        "TL331 powered from the OR bus so inputs\n"
        "can see pack voltage. Conducting ideal diode:\n"
        "anode (PROT) is ~20 mV above cathode (OR)\n"
        "-> output HIGH. Both HIGH = load sharing.\n"
        "1M pulldown on PROT keeps a UVLO-cut pack LOW.\n"
        "Firmware ignores ACTIVE when VALID is low.",
        401, yb + 122, size=1.05,
    )

    # chassis, shifted down
    yc = 412
    # A2 height is 420, so chassis must fit above 410. Move chassis into remaining space? 
    # yb+158 = 404. Not enough. Put chassis on the right of section 3? Already used.
    # Use lower area by shrinking: place chassis at y 408 is too low.
    # I'll place chassis notes only if space. Better extend? A2 is 420 mm tall.
    # Place chassis block at x 12, y 408 is clipped.
    # Instead put chassis at bottom-left inside? No room.
    # I'll draw chassis in the gap? Let's put it at y=406 with smaller symbols — still tight.
    # Change paper to A1 if needed after seeing.
    mh_y = 0

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print("Generated", sh.filename)


if __name__ == "__main__":
    build_power()
