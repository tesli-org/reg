#!/usr/bin/env python3
"""REG v2 Channel A module (mod-cha) schematic generator.

Reuses the r1b Channel A circuit (reg-v1/scripts/sheet_channel_a.py) and the r1b
TPS7A4101 -> LT3042 bias chain, and adds the r2 module interface
(reg-v2/module-interface.md): J1 BHR-12-VUA, CH_EN inversion, TMP118, ADS1115.
"""
import os
from mod_cha_common import *

R04 = FP_R0402
C04 = FP_C0402


def stub_label(sh, pt, name, side="left", dx=5.08, angle=None):
    x, y = pt
    if side == "left":
        sh.wire(x, y, x - dx, y)
        sh.label(name, x - dx, y, angle=0 if angle is None else angle, justify="right")
    elif side == "right":
        sh.wire(x, y, x + dx, y)
        sh.label(name, x + dx, y, angle=0 if angle is None else angle, justify="left")
    elif side == "up":
        sh.wire(x, y, x, y - dx)
        sh.label(name, x, y - dx, angle=90, justify="left")
    elif side == "down":
        sh.wire(x, y, x, y + dx)
        sh.label(name, x, y + dx, angle=270, justify="right")


def vcap(sh, ref, val, x, ytop, mpn, fp=C04, rail=None, label_rail=None, pwr_flag=False):
    """Vertical capacitor: top pin at ytop connected to rail (power symbol) or label_rail; bottom to GND."""
    c = sh.add_sym("Device:C", ref, val, x, ytop + 3.81, footprint=fp, mpn=mpn,
                   ref_offset=(2.8, -1.5), val_offset=(2.8, 1.5))
    sh.wire(x, ytop, x, c["1"][1])
    if rail:
        sh.add_pwr(rail, x, ytop)
    if label_rail:
        sh.label(label_rail, x, ytop, angle=90, justify="left")
    if pwr_flag:
        sh.wire(x, ytop, x, ytop - 3.81)
        sh.add_pwr("PWR_FLAG", x, ytop - 3.81)
    wire_to_gnd(sh, c["2"], dy=3.81)
    return c


def build():
    ensure_shield_symbol()
    sh = ModSheet("mod-cha.kicad_sch", "REG v2 Channel A module", ROOT_UUID, ROOT_UUID, 1,
                  project_name="mod-cha", custom_lib_paths=CUSTOM_LIBS, is_root=True, paper="A2")

    # ---------------- frames ----------------
    sh.rect(15, 15, 200, 128)
    sh.text("1. MODULE CONNECTOR J1 (ADAM TECH BHR-12-VUA, 2x6 KEYED) + CH_EN INVERSION", 18, 20, size=1.5, bold=True)
    sh.rect(205, 15, 330, 128)
    sh.text("2. LOCAL ANALOG LDO +2V8_CHA (LP5907-2.8 FROM +5V)", 208, 20, size=1.5, bold=True)
    sh.rect(335, 15, 580, 128)
    sh.text("3. 12.0 V AVALANCHE BIAS: VPACK -> TPS7A4101 (13.5 V) -> LT3042 (12 V) -> 3x RC", 338, 20, size=1.5, bold=True)
    sh.rect(15, 133, 580, 300)
    sh.text("4. AVALANCHE DIODE (BZX84B10 @ 200 uA) -> 2x AC-COUPLED OPA356 (G = 247x) -> TLV3501 + 12-TURN TRIMMER -> 33R -> RNG_OUT", 18, 138, size=1.5, bold=True)
    sh.rect(15, 305, 465, 400)
    sh.text("5. HOUSEKEEPING: TMP118MBIYMSR (0x49, MODULE SERIAL + TEMPERATURE) AND ADS1115IDGSR (0x48, HEALTH ADC)", 18, 310, size=1.5, bold=True)

    # ================= 1. Connector =================
    j1 = sh.add_sym("Connector_Generic:Conn_02x06_Odd_Even", "J1", "BHR-12-VUA", 63.5, 55.88,
                    footprint="Connector_IDC:IDC-Header_2x06_P2.54mm_Vertical", mpn="BHR-12-VUA",
                    ref_offset=(1.27, -10.16), val_offset=(1.27, 12.7))
    # odd pins on the left: plain labels, staggered stub lengths
    stub_label(sh, j1["1"], "VPACK", "left", 15.24)
    stub_label(sh, j1["3"], "+5V", "left", 7.62)
    stub_label(sh, j1["5"], "+3V3", "left", 15.24)
    stub_label(sh, j1["7"], "RNG_OUT", "left", 7.62)
    stub_label(sh, j1["9"], "CH_EN", "left", 15.24)
    stub_label(sh, j1["11"], "SCL", "left", 7.62)
    # even pins on the right: SDA on pin 10, all others to a common GND bus
    stub_label(sh, j1["10"], "SDA", "right", 5.08)
    gx = j1["2"][0] + 12.7
    ys = []
    for p in ("2", "4", "6", "8", "12"):
        x, y = j1[p]
        sh.wire(x, y, gx, y)
        ys.append(y)
    gbot = max(ys) + 5.08
    sh.wire(gx, min(ys), gx, gbot)
    for y in ys[1:]:
        sh.junc(gx, y)
    sh.add_pwr("GND", gx, gbot)
    # PWR_FLAGs for rails arriving through passive connector pins, drawn separately for clarity
    for i, net in enumerate(("VPACK", "+5V", "+3V3", "GND")):
        fx = 104.14 + i * 22.86
        fy = 76.2
        sh.add_pwr("PWR_FLAG", fx, fy)
        sh.wire(fx, fy, fx, fy + 5.08)
        if net == "GND":
            sh.add_pwr("GND", fx, fy + 5.08)
        elif net in ("+5V", "+3V3"):
            sh.wire(fx, fy + 5.08, fx + 5.08, fy + 5.08)
            sh.label(net, fx + 5.08, fy + 5.08)
        else:
            sh.label(net, fx, fy + 5.08, angle=270, justify="right")

    sh.text("Pin  Signal    Direction\n 1   VPACK     in (15-21 V, bias chain)\n 2   GND\n 3   +5V       in (2.8 V LDO, bias EN)\n 4   GND\n 5   +3V3      in (housekeeping)\n 6   GND\n 7   RNG_OUT   out (via 33R)\n 8   GND\n 9   CH_EN     in (high = enabled)\n10   SDA       bidir\n11   SCL       in\n12   GND\nNo I2C pull-ups on the module (main board, 4.7k).\nCable <= 300 mm recommended, 500 mm max.", 103, 44, size=1.15)

    # ---- CH_EN inversion ----
    # CH_EN -- 1k -- gate; 100k pull-down on CH_EN; drain = SHDN_CMP with 100k pull-up to +2V8_CHA
    ch_y = 101.6
    sh.label("CH_EN", 30.48, ch_y, justify="right")
    sh.wire(30.48, ch_y, 45.72, ch_y)
    rpd = sh.add_sym("Device:R", "R45", "100k", 33.02, ch_y + 6.35, footprint=R04, mpn="RC0402FR-07100KL",
                     ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(33.02, ch_y, 33.02, rpd["1"][1])
    sh.junc(33.02, ch_y)
    wire_to_gnd(sh, rpd["2"], dy=3.81)
    rg = sh.add_sym("Device:R", "R46", "1k", 45.72 + 3.81, ch_y, angle=90, footprint=R04, mpn="RC0402FR-071KL",
                    ref_offset=(0, -3.0), val_offset=(0, 3.0))
    q1 = sh.add_sym("Transistor_FET:BSS138", "Q1", "BSS138", 60.96, ch_y, footprint=FP_SOT23, mpn="BSS138LT1G",
                    ref_offset=(5.5, -1.5), val_offset=(5.5, 1.5))
    sh.wire(rg["2"][0], ch_y, q1["1"][0], q1["1"][1])
    wire_to_gnd(sh, q1["2"], dy=3.81)
    dx = q1["3"][0]
    sh.wire(dx, q1["3"][1], dx, ch_y - 12.7)
    rpu = sh.add_sym("Device:R", "R43", "100k", 76.2, ch_y - 12.7 + 0, angle=90, footprint=R04, mpn="RC0402FR-07100KL",
                     ref_offset=(0, -3.0), val_offset=(0, 3.0))
    sh.wire(dx, ch_y - 12.7, rpu["1"][0], rpu["1"][1])
    sh.wire(rpu["2"][0], ch_y - 12.7, rpu["2"][0] + 5.08, ch_y - 12.7)
    sh.label("+2V8_CHA", rpu["2"][0] + 5.08, ch_y - 12.7)
    sh.wire(dx, ch_y - 12.7, dx, ch_y - 17.78)
    sh.label("SHDN_CMP", dx, ch_y - 17.78, angle=90, justify="left")
    sh.junc(dx, ch_y - 12.7)
    sh.text("CH_EN high (3.3 V): Q1 on, SHDN_CMP low -> comparator enabled.\nCH_EN low / unplugged / RP2040 reset: R45 holds gate low,\nR43 pulls SHDN_CMP to 2.8 V -> comparator shut down (output Hi-Z).\nSHDN never sees 3.3 V (limit V+ + 0.3 V).", 110, 106, size=1.15)

    # ---- shield can ----
    sc = sh.add_sym("reg-v1:Shield_Can", "SH1", "RF SHIELD CAN", 185.42, 55.88, footprint="RF_Shielding:Shield_Can",
                    mpn="", ref_offset=(0, -7.62), val_offset=(0, 7.62))
    wire_to_gnd(sh, sc["1"], dy=3.81)
    sh.text("Shield can over the analog section,\ntied to module GND only.\nOne ground path to main: J1 GND pins.\nNylon (non-conductive) standoffs.", 151, 35, size=1.15)

    # ================= 2. LP5907-2.8 =================
    fb2 = sh.add_sym("Device:FerriteBead", "FB2", "600R@100M", 228.6, 60.96, angle=90,
                     footprint=FP_FB0402, mpn="BLM15PX601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    wire_to_pwr(sh, "+5V", fb2["1"], dy=-7.62)
    u6 = sh.add_sym("Regulator_Linear:LP5907MFX-2.8", "U6", "LP5907MFX-2.8", 264.16, 63.5,
                    footprint=FP_SOT23_5, mpn="LP5907MFX-2.8/NOPB", ref_offset=(0, -10), val_offset=(0, 11))
    sh.wire_pts([fb2["2"], (248.92, fb2["2"][1]), u6["1"]])
    sh.wire_pts([(248.92, u6["1"][1]), (248.92, u6["3"][1]), u6["3"]])
    sh.junc(248.92, u6["1"][1])
    wire_to_gnd(sh, u6["2"], dy=7.62)
    sh.nc(*u6["4"])
    c25 = sh.add_sym("Device:C", "C25", "1uF", 240.03, 72, footprint=C04, mpn="CL05A105KA5NQNC",
                     ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    sh.wire(240.03, fb2["2"][1], c25["1"][0], c25["1"][1])
    sh.junc(240.03, fb2["2"][1])
    sh.add_pwr("PWR_FLAG", 240.03, fb2["2"][1] - 5.08)
    sh.wire(240.03, fb2["2"][1], 240.03, fb2["2"][1] - 5.08)
    wire_to_gnd(sh, c25["2"])
    c26 = sh.add_sym("Device:C", "C26", "10uF", 288.29, 72, footprint=FP_C0805, mpn="CL21A106KAYNNNE",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(u6["5"][0], u6["5"][1], 300.99, u6["5"][1])
    sh.wire(288.29, u6["5"][1], c26["1"][0], c26["1"][1])
    sh.junc(288.29, u6["5"][1])
    wire_to_gnd(sh, c26["2"])
    sh.label("+2V8_CHA", 278.13, u6["5"][1])
    add_tp(sh, "TP14", "TP_2V8_CHA", (300.99, u6["5"][1]), dy=-7.62)
    sh.junc(300.99, u6["5"][1])
    sh.text("Dedicated LDO for Channel A analog only\n(6.5 uVrms, 82 dB PSRR).\nLocal star-ground island inside the shield.", 210, 100, size=1.15)

    # ================= 3. Bias chain =================
    fb3 = sh.add_sym("Device:FerriteBead", "FB3", "600R@100M", 353.06, 52.07, angle=90,
                     footprint=FP_FB0402, mpn="BLM15PX601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(fb3["1"][0], fb3["1"][1], fb3["1"][0] - 7.62, fb3["1"][1])
    sh.label("VPACK", fb3["1"][0] - 7.62, fb3["1"][1], justify="right")
    add_tp(sh, "TP1", "TP_VPACK", (fb3["1"][0] - 5.08, fb3["1"][1]), dy=-7.62)
    sh.junc(fb3["1"][0] - 5.08, fb3["1"][1])

    u7 = sh.add_sym("Regulator_Linear:TPS7A4101DGN", "U7", "TPS7A4101DGN", 391.16, 62.23,
                    footprint="Package_SO:MSOP-8-1EP_3x3mm_P0.65mm_EP1.73x1.85mm",
                    mpn="TPS7A4101DGNT", ref_offset=(0, -12), val_offset=(0, 12))
    sh.wire_pts([fb3["2"], (368.3, fb3["2"][1]), (368.3, u7["8"][1]), u7["8"]])
    # EN from connector +5V, with local 100k discharge resistor R84 on +5V
    en = u7["5"]
    ex = 375.92
    sh.wire(en[0], en[1], ex, en[1])
    rd = sh.add_sym("Device:R", "R84", "100k", ex, en[1] + 10.16, footprint=R04,
                    mpn="RC0402FR-07100KL", ref_offset=(-6.5, -1.4), val_offset=(-6.5, 1.4))
    sh.wire(ex, en[1], rd["1"][0], rd["1"][1])
    wire_to_gnd(sh, rd["2"], dy=3.81)
    sh.junc(ex, en[1])
    sh.wire(ex, en[1], ex - 5.08, en[1])
    sh.wire(ex - 5.08, en[1], ex - 5.08, en[1] + 27.94)
    sh.add_pwr("+5V", ex - 5.08, en[1] + 27.94, angle=180)
    # TP2: standalone +5V test point in open space
    tp2 = sh.add_sym("Connector:TestPoint", "TP2", "TP_5V", 496.57, 101.6, footprint=FP_TP, mpn="5015")
    sh.wire(496.57, 101.6, 496.57, 106.68)
    sh.wire(496.57, 106.68, 508.0, 106.68)
    sh.add_pwr("+5V", 508.0, 106.68)
    wire_to_gnd(sh, u7["4"], dy=6.35)
    for pin in ("3", "6", "7"):
        sh.nc(*u7[pin])

    c27 = sh.add_sym("Device:C", "C27", "2.2uF 100V", 360.68, 72, footprint=FP_C1206, mpn="12061C225KAT2A",
                     ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(360.68, fb3["2"][1], c27["1"][0], c27["1"][1])
    sh.junc(360.68, fb3["2"][1])
    sh.add_pwr("PWR_FLAG", 368.3, fb3["2"][1] - 5.08)
    sh.wire(368.3, fb3["2"][1], 368.3, fb3["2"][1] - 5.08)
    sh.junc(368.3, fb3["2"][1])
    wire_to_gnd(sh, c27["2"])

    sh.wire_pts([u7["1"], (u7["1"][0], 44.45), (439.42, 44.45)])
    sh.label("+13V5_PRE", 403.86, 44.45)

    r24 = sh.add_sym("Device:R", "R24", "105k 1%", 419.1, 58.42, footprint=R04, mpn="RC0402FR-13105KL",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    r25 = sh.add_sym("Device:R", "R25", "10.0k 1%", 419.1, 76.2, footprint=R04, mpn="RC0402FR-0710KL",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(419.1, 44.45, r24["1"][0], r24["1"][1])
    sh.junc(419.1, 44.45)
    sh.wire(r24["2"][0], r24["2"][1], r25["1"][0], r25["1"][1])
    wire_to_gnd(sh, r25["2"])
    fb_y = (r24["2"][1] + r25["1"][1]) / 2
    sh.wire_pts([u7["2"], (407.67, u7["2"][1]), (407.67, fb_y), (419.1, fb_y)])
    sh.junc(419.1, fb_y)

    c28 = sh.add_sym("Device:C", "C28", "4.7uF 25V", 431.8, 58.42, footprint=FP_C0805, mpn="CL21B475KAFNNNE",
                     ref_offset=(3.5, -1.5), val_offset=(3.5, 1.5))
    sh.wire(431.8, 44.45, c28["1"][0], c28["1"][1])
    sh.junc(431.8, 44.45)
    wire_to_gnd(sh, c28["2"])

    u8 = sh.add_sym("Regulator_Linear:LT3042xMSE", "U8", "LT3042EMSE", 461.01, 62.23,
                    footprint="Package_SO:MSOP-10-1EP_3x3mm_P0.5mm_EP1.68x1.88mm",
                    mpn="LT3042EMSE#PBF", ref_offset=(0, -13), val_offset=(0, 14))
    sh.wire_pts([(439.42, 44.45), (439.42, u8["1"][1]), u8["1"]])
    sh.wire_pts([(439.42, u8["1"][1]), (439.42, u8["3"][1]), u8["3"]])
    sh.junc(439.42, u8["1"][1])
    wire_to_gnd(sh, u8["8"], dy=7.62)
    # ILIM to GND, routed left so the wire does not run through the SET pin below it
    il = u8["5"]
    sh.wire(il[0], il[1], il[0] - 6.35, il[1])
    sh.wire(il[0] - 6.35, il[1], il[0] - 6.35, il[1] + 15.24)
    sh.add_pwr("GND", il[0] - 6.35, il[1] + 15.24)
    sh.nc(*u8["4"])
    sh.wire(u8["6"][0], u8["6"][1], u8["6"][0] + 5.08, u8["6"][1])
    wire_to_gnd(sh, (u8["6"][0] + 5.08, u8["6"][1]), dy=5.08)

    r26 = sh.add_sym("Device:R", "R26", "120k 0.1%", 441.96, 86.36, footprint=R04, mpn="RT0402BRD07120KL",
                     ref_offset=(-8.0, -1.5), val_offset=(-8.0, 1.5))
    c29 = sh.add_sym("Device:C", "C29", "4.7uF 25V", 449.58, 86.36, footprint=FP_C0805, mpn="CL21B475KAFNNNE",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    st = u8["7"]
    sh.wire(st[0], st[1], st[0], st[1] + 6.35)
    sh.wire_pts([(st[0], st[1] + 6.35), (441.96, st[1] + 6.35), r26["1"]])
    sh.wire(449.58, st[1] + 6.35, 449.58, c29["1"][1])
    sh.junc(449.58, st[1] + 6.35)
    wire_to_gnd(sh, r26["2"])
    wire_to_gnd(sh, c29["2"])

    out12_y = u8["10"][1]
    sh.wire(u8["10"][0], out12_y, 489.0, out12_y)
    sh.wire_pts([u8["9"], (479.0, u8["9"][1]), (479.0, out12_y)])
    sh.junc(479.0, out12_y)

    c30 = sh.add_sym("Device:C", "C30", "4.7uF 25V", 485.14, out12_y + 12.7, footprint=FP_C0805, mpn="CL21B475KAFNNNE",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(485.14, out12_y, c30["1"][0], c30["1"][1])
    sh.junc(485.14, out12_y)
    wire_to_gnd(sh, c30["2"])

    rc_x = 497.84
    prev_x = 489.0
    for rref, cref in [("R27", "C31"), ("R28", "C32"), ("R29", "C33")]:
        rp = sh.add_sym("Device:R", rref, "1k", rc_x, out12_y, angle=90, footprint=R04, mpn="RC0402FR-071KL",
                        ref_offset=(0, -3.5), val_offset=(0, 3.5))
        sh.wire(prev_x, out12_y, rp["1"][0], rp["1"][1])
        node_x = rp["2"][0] + 5.08
        sh.wire(rp["2"][0], out12_y, node_x, out12_y)
        cp = sh.add_sym("Device:C", cref, "10uF 25V", node_x, out12_y + 12.7, footprint=FP_C0805,
                        mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
        sh.wire(node_x, out12_y, cp["1"][0], cp["1"][1])
        sh.junc(node_x, out12_y)
        wire_to_gnd(sh, cp["2"])
        prev_x = node_x
        rc_x = node_x + 10.16

    sh.wire(prev_x, out12_y, 566.42, out12_y)
    sh.label("VBIAS_12V", 543.56, out12_y)
    add_tp(sh, "TP3", "TP_VBIAS", (560.07, out12_y), dy=-7.62)
    sh.junc(560.07, out12_y)

    # AIN0 divider 100k / 20k -> 2.0 V at 12 V
    r30 = sh.add_sym("Device:R", "R30", "100k 0.1%", 566.42, out12_y + 10.16, footprint=R04, mpn="RT0402BRD07100KL",
                     ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    r31 = sh.add_sym("Device:R", "R31", "20k 0.1%", 566.42, out12_y + 27.94, footprint=R04, mpn="RT0402BRD0720KL",
                     ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(566.42, out12_y, r30["1"][0], r30["1"][1])
    sh.wire(r30["2"][0], r30["2"][1], r31["1"][0], r31["1"][1])
    wire_to_gnd(sh, r31["2"])
    vb_mid = (r30["2"][1] + r31["1"][1]) / 2
    sh.wire(566.42, vb_mid, 560.07, vb_mid)
    sh.junc(566.42, vb_mid)
    c34 = sh.add_sym("Device:C", "C34", "100nF", 560.07, vb_mid + 10.16, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(560.07, vb_mid, c34["1"][0], c34["1"][1])
    wire_to_gnd(sh, c34["2"])
    sh.wire(566.42, vb_mid, 570.23, vb_mid)
    sh.wire(570.23, vb_mid, 570.23, vb_mid - 3.81)
    sh.label("ADC_VBIAS", 570.23, vb_mid - 3.81)
    sh.text("U7 EN follows connector +5V (R84 100k discharges +5V locally).\nBias chain is NOT switched by CH_EN.\nVout U7 = 1.176 x (1 + 105k/10.0k) = 13.52 V; U8 = 100 uA x 120k = 12.00 V.", 338, 112, size=1.15)

    # ================= 4. Noise chain =================
    r32 = sh.add_sym("Device:R", "R32", "10k 0.1%", 34.29, 244, footprint=R04, mpn="RT0402BRD0710KL",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    r33 = sh.add_sym("Device:R", "R33", "10k 0.1%", 34.29, 262, footprint=R04, mpn="RT0402BRD0710KL",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(34.29, r32["1"][1] - 5.08, 34.29, r32["1"][1])
    sh.label("+2V8_CHA", 34.29, r32["1"][1] - 5.08, justify="right")
    sh.wire(r32["2"][0], r32["2"][1], r33["1"][0], r33["1"][1])
    wire_to_gnd(sh, r33["2"])
    vref_y = (r32["2"][1] + r33["1"][1]) / 2
    sh.wire(34.29, vref_y, 56, vref_y)
    sh.junc(34.29, vref_y)
    c35 = sh.add_sym("Device:C", "C35", "10uF", 50, vref_y + 10.16, footprint=FP_C0805, mpn="CL21A106KAYNNNE",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(50, vref_y, c35["1"][0], c35["1"][1])
    sh.junc(50, vref_y)
    wire_to_gnd(sh, c35["2"])
    sh.label("VREF_CHA", 56, vref_y)

    r34 = sh.add_sym("Device:R", "R34", "10k 1%", 44.45, 162, footprint=R04, mpn="RC0402FR-0710KL",
                     ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(44.45, r34["1"][1] - 5.08, 44.45, r34["1"][1])
    sh.label("VBIAS_12V", 44.45, r34["1"][1] - 5.08, justify="right")
    d3 = sh.add_sym("Device:D_Zener", "D3", "BZX84B10", 44.45, 184, angle=270,
                    footprint=FP_SOT23, mpn="BZX84B10LT1G", ref_offset=(4.5, -2.0), val_offset=(4.5, 2.0))
    sh.wire(r34["2"][0], r34["2"][1], d3["1"][0], d3["1"][1])
    wire_to_gnd(sh, d3["2"], dy=5.08)

    sig_y = 173.99
    sh.junc(44.45, sig_y)
    add_tp(sh, "TP4", "TP_CHA_RAW", (54.61, sig_y), dy=-10.16)
    sh.wire(44.45, sig_y, 64, sig_y)
    sh.junc(54.61, sig_y)

    # AIN1 sense: 4.7M / 1.2M divider (ratio 0.2034) + 100nF, from the Zener cathode node
    sh.wire(44.45, sig_y, 30.48, sig_y)
    sh.junc(44.45, sig_y)
    r86 = sh.add_sym("Device:R", "R86", "4.7M 1%", 30.48, sig_y + 8.89, footprint=R04, mpn="RC0402FR-074M7L",
                     ref_offset=(-7.0, -1.5), val_offset=(-7.0, 1.5))
    sh.wire(30.48, sig_y, 30.48, r86["1"][1])
    r87 = sh.add_sym("Device:R", "R87", "1.2M 1%", 30.48, sig_y + 26.67, footprint=R04, mpn="RC0402FR-071M2L",
                     ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(r86["2"][0], r86["2"][1], r87["1"][0], r87["1"][1])
    wire_to_gnd(sh, r87["2"], dy=3.81)
    zn_mid = (r86["2"][1] + r87["1"][1]) / 2
    sh.wire(30.48, zn_mid, 38.1, zn_mid)
    sh.junc(30.48, zn_mid)
    c82 = sh.add_sym("Device:C", "C82", "100nF", 38.1, zn_mid + 8.89, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(2.8, -1.5), val_offset=(2.8, 1.5))
    sh.wire(38.1, zn_mid, 38.1, c82["1"][1])
    sh.wire(30.48, zn_mid, 27.94, zn_mid)
    sh.label("ADC_ZENER", 27.94, zn_mid, justify="right")
    wire_to_gnd(sh, c82["2"], dy=3.81)

    # Stage 1
    c36 = sh.add_sym("Device:C", "C36", "1uF FILM", 68, sig_y, angle=90, footprint=FP_FILM, mpn="B32529C0105J000",
                     ref_offset=(0, -3.8), val_offset=(0, 3.8))
    sh.wire(64, sig_y, c36["1"][0], c36["1"][1])
    sh.wire(c36["2"][0], sig_y, 92, sig_y)
    r35 = sh.add_sym("Device:R", "R35", "100k", 84, sig_y + 12.7, footprint=R04, mpn="RC0402FR-07100KL",
                     ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(84, sig_y, r35["1"][0], r35["1"][1])
    sh.junc(84, sig_y)
    sh.wire(84, r35["2"][1], 84, r35["2"][1] + 5.08)
    sh.label("VREF_CHA", 84, r35["2"][1] + 5.08, justify="right")

    u9 = sh.add_sym("Amplifier_Operational:OPA356xxDBV", "U9", "OPA356", 118, sig_y + 2.54,
                    footprint=FP_SOT23_5, mpn="OPA356AIDBVR", ref_offset=(0, -11), val_offset=(0, 12))
    sh.wire(92, sig_y, u9["3"][0], u9["3"][1])
    sh.wire(u9["5"][0], u9["5"][1], u9["5"][0], u9["5"][1] - 5.08)
    sh.label("+2V8_CHA", u9["5"][0], u9["5"][1] - 5.08)
    wire_to_gnd(sh, u9["2"], dy=5.08)
    c37 = sh.add_sym("Device:C", "C37", "100nF", 104, 154, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(-6.0, -1.5), val_offset=(-6.0, 1.5))
    sh.wire(104, c37["1"][1] - 3.81, 104, c37["1"][1])
    sh.label("+2V8_CHA", 104, c37["1"][1] - 3.81, justify="right")
    wire_to_gnd(sh, c37["2"], dy=3.81)

    r36 = sh.add_sym("Device:R", "R36", "10k 1%", 118, 206, angle=90, footprint=R04, mpn="RC0402FR-0710KL",
                     ref_offset=(0, -3.5), val_offset=(0, 3.5))
    c38 = sh.add_sym("Device:C", "C38", "2.2pF", 118, 218, angle=90, footprint=C04, mpn="GRM1555C1H2R2CA01D",
                     ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([u9["4"], (104, u9["4"][1]), (104, 218), c38["1"]])
    sh.wire(104, 206, r36["1"][0], r36["1"][1])
    sh.junc(104, 206)
    sh.wire_pts([u9["1"], (136, u9["1"][1]), (136, 218), c38["2"]])
    sh.wire(136, 206, r36["2"][0], r36["2"][1])
    sh.junc(136, 206)
    r37 = sh.add_sym("Device:R", "R37", "680R 1%", 104, 232, footprint=R04, mpn="RC0402FR-07680RL",
                     ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    c39 = sh.add_sym("Device:C", "C39", "1uF FILM", 104, 248, footprint=FP_FILM, mpn="B32529C0105J000",
                     ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(104, 218, r37["1"][0], r37["1"][1])
    sh.junc(104, 218)
    sh.wire(r37["2"][0], r37["2"][1], c39["1"][0], c39["1"][1])
    sh.wire(104, c39["2"][1], 104, c39["2"][1] + 5.08)
    sh.label("VREF_CHA", 104, c39["2"][1] + 5.08, justify="right")

    # Stage 2
    s2_y = u9["1"][1]
    c40 = sh.add_sym("Device:C", "C40", "1uF FILM", 156, s2_y, angle=90, footprint=FP_FILM, mpn="B32529C0105J000",
                     ref_offset=(0, -3.8), val_offset=(0, 3.8))
    sh.wire(136, s2_y, c40["1"][0], c40["1"][1])
    sh.junc(136, s2_y)
    sh.wire(c40["2"][0], s2_y, 182, s2_y)
    r38 = sh.add_sym("Device:R", "R38", "100k", 174, s2_y + 12.7, footprint=R04, mpn="RC0402FR-07100KL",
                     ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(174, s2_y, r38["1"][0], r38["1"][1])
    sh.junc(174, s2_y)
    sh.wire(174, r38["2"][1], 174, r38["2"][1] + 5.08)
    sh.label("VREF_CHA", 174, r38["2"][1] + 5.08, justify="right")
    u10 = sh.add_sym("Amplifier_Operational:OPA356xxDBV", "U10", "OPA356", 208, s2_y + 2.54,
                     footprint=FP_SOT23_5, mpn="OPA356AIDBVR", ref_offset=(0, -11), val_offset=(0, 12))
    sh.wire(182, s2_y, u10["3"][0], u10["3"][1])
    sh.wire(u10["5"][0], u10["5"][1], u10["5"][0], u10["5"][1] - 5.08)
    sh.label("+2V8_CHA", u10["5"][0], u10["5"][1] - 5.08)
    wire_to_gnd(sh, u10["2"], dy=5.08)
    c41 = sh.add_sym("Device:C", "C41", "100nF", 194, 154, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(-6.0, -1.5), val_offset=(-6.0, 1.5))
    sh.wire(194, c41["1"][1] - 3.81, 194, c41["1"][1])
    sh.label("+2V8_CHA", 194, c41["1"][1] - 3.81, justify="right")
    wire_to_gnd(sh, c41["2"], dy=3.81)
    r39 = sh.add_sym("Device:R", "R39", "10k 1%", 208, 208, angle=90, footprint=R04, mpn="RC0402FR-0710KL",
                     ref_offset=(0, -3.5), val_offset=(0, 3.5))
    c42 = sh.add_sym("Device:C", "C42", "2.7pF", 208, 220, angle=90, footprint=C04, mpn="GRM1555C1H2R7CA01D",
                     ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([u10["4"], (194, u10["4"][1]), (194, 220), c42["1"]])
    sh.wire(194, 208, r39["1"][0], r39["1"][1])
    sh.junc(194, 208)
    sh.wire_pts([u10["1"], (228, u10["1"][1]), (228, 220), c42["2"]])
    sh.wire(228, 208, r39["2"][0], r39["2"][1])
    sh.junc(228, 208)
    r40 = sh.add_sym("Device:R", "R40", "680R 1%", 194, 234, footprint=R04, mpn="RC0402FR-07680RL",
                     ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    c43 = sh.add_sym("Device:C", "C43", "1uF FILM", 194, 250, footprint=FP_FILM, mpn="B32529C0105J000",
                     ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(194, 220, r40["1"][0], r40["1"][1])
    sh.junc(194, 220)
    sh.wire(r40["2"][0], r40["2"][1], c43["1"][0], c43["1"][1])
    sh.wire(194, c43["2"][1], 194, c43["2"][1] + 5.08)
    sh.label("VREF_CHA", 194, c43["2"][1] + 5.08, justify="right")

    comp_y = u10["1"][1]
    sh.wire(228, comp_y, 310, comp_y)
    sh.junc(228, comp_y)
    add_tp(sh, "TP5", "TP_CHA_OUT", (250, comp_y), dy=-12.7)
    sh.junc(250, comp_y)

    # Comparator threshold
    r41 = sh.add_sym("Device:R", "R41", "47k 0.1%", 270, 200, footprint=R04, mpn="RT0402BRD0747KL",
                     ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    rv1 = sh.add_sym("Device:R_Potentiometer", "RV1", "10k 12-TURN", 270, 218, footprint=FP_POT, mpn="3224W-1-103E",
                     ref_offset=(-10.0, -1.5), val_offset=(-10.0, 1.5))
    r42 = sh.add_sym("Device:R", "R42", "47k 0.1%", 270, 236, footprint=R04, mpn="RT0402BRD0747KL",
                     ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(270, r41["1"][1] - 5.08, 270, r41["1"][1])
    sh.label("+2V8_CHA", 270, r41["1"][1] - 5.08, justify="right")
    sh.wire(r41["2"][0], r41["2"][1], rv1["1"][0], rv1["1"][1])
    sh.wire(rv1["3"][0], rv1["3"][1], r42["1"][0], r42["1"][1])
    wire_to_gnd(sh, r42["2"])
    c44 = sh.add_sym("Device:C", "C44", "100nF", 290, 228, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(rv1["2"][0], rv1["2"][1], 298, rv1["2"][1])
    sh.wire(290, rv1["2"][1], c44["1"][0], c44["1"][1])
    sh.junc(290, rv1["2"][1])
    wire_to_gnd(sh, c44["2"])

    u11 = sh.add_sym("Comparator:TLV3501AIDBV", "U11", "TLV3501AIDBV", 328, comp_y + 2.54,
                     footprint=FP_SOT23_6, mpn="TLV3501AIDBVR", ref_offset=(0, -12), val_offset=(0, 14))
    sh.wire(310, comp_y, u11["3"][0], u11["3"][1])
    sh.wire_pts([(298, rv1["2"][1]), (298, u11["1"][1]), u11["1"]])
    sh.wire(u11["4"][0], u11["4"][1], u11["4"][0], u11["4"][1] - 5.08)
    sh.label("+2V8_CHA", u11["4"][0], u11["4"][1] - 5.08)
    wire_to_gnd(sh, u11["2"], dy=7.62)
    c45 = sh.add_sym("Device:C", "C45", "100nF", 346, 154, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(346, c45["1"][1] - 3.81, 346, c45["1"][1])
    sh.label("+2V8_CHA", 346, c45["1"][1] - 3.81)
    wire_to_gnd(sh, c45["2"], dy=3.81)

    # SHDN from inverter
    sh.wire_pts([u11["6"], (u11["6"][0], 212), (368, 212)])
    sh.label("SHDN_CMP", 368, 212)

    # Output through 33R -> RNG_OUT, TP6 on comparator side of 33R
    r44 = sh.add_sym("Device:R", "R44", "33R", 354, u11["5"][1], angle=90, footprint=R04, mpn="RC0402FR-0733RL",
                     ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(u11["5"][0], u11["5"][1], r44["1"][0], r44["1"][1])
    add_tp(sh, "TP6", "TP_CHA_BIT", (344.17, u11["5"][1]), dy=-10.16)
    sh.junc(344.17, u11["5"][1])
    sh.wire(r44["2"][0], u11["5"][1], 372, u11["5"][1])
    sh.label("RNG_OUT", 372, u11["5"][1])

    sh.text("AIN1 sense: R86 4.7M / R87 1.2M (x0.2034) + C82 100nF.\n10 V -> 2.034 V; 12 V (D3 open) -> 2.441 V.\nZener node 9.8-10.2 V -> 1.99-2.07 V.\nDivider load 1.69 uA at 10 V (0.85% of 200 uA bias).", 18, 285, size=1.15)
    sh.text("CHANNEL A SUMMARY:\n- Noise element: BZX84B10 (10 V +/-2% avalanche Zener @ 200 uA)\n- Amp: 2x OPA356, G_tot = 247x (+47.8 dB), BW ~ 4.6 MHz, f_HP = 1.6 Hz\n- Comparator: TLV3501 (4.5 ns), fixed 12-turn cermet threshold (no digital lines)\n- Analog section inside soldered RF shield can SH1 on local analog ground island.\n- C36/C39/C40/C43 are 1 uF PET film (low piezoelectric noise).", 330, 236, size=1.15)

    # ================= 5. Housekeeping =================
    # +3V3 ferrite -> +3V3_HK
    fb6 = sh.add_sym("Device:FerriteBead", "FB6", "600R@100M", 40.64, 330.2, angle=90, footprint=FP_FB0402,
                     mpn="BLM15PX601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(fb6["1"][0], fb6["1"][1], fb6["1"][0] - 7.62, fb6["1"][1])
    sh.add_pwr("+3V3", fb6["1"][0] - 7.62, fb6["1"][1], angle=90)
    sh.wire(fb6["2"][0], fb6["2"][1], 81.28, fb6["2"][1])
    sh.label("+3V3_HK", 60.96, fb6["2"][1])
    c83 = sh.add_sym("Device:C", "C83", "1uF", 55.88, 337.82, footprint=C04, mpn="CL05A105KA5NQNC",
                     ref_offset=(2.8, -1.5), val_offset=(2.8, 1.5))
    sh.wire(55.88, fb6["2"][1], 55.88, c83["1"][1])
    sh.junc(55.88, fb6["2"][1])
    wire_to_gnd(sh, c83["2"], dy=3.81)
    sh.wire(50.8, fb6["2"][1], 50.8, fb6["2"][1] - 5.08)
    sh.junc(50.8, fb6["2"][1])
    sh.add_pwr("PWR_FLAG", 50.8, fb6["2"][1] - 5.08)
    add_tp(sh, "TP13", "TP_3V3_HK", (71.12, fb6["2"][1]), dy=-7.62)
    sh.junc(71.12, fb6["2"][1])
    c84 = sh.add_sym("Device:C", "C84", "100nF", 81.28, 337.82, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(2.8, -1.5), val_offset=(2.8, 1.5))
    sh.wire(81.28, fb6["2"][1], 81.28, c84["1"][1])
    sh.junc(81.28, fb6["2"][1])
    wire_to_gnd(sh, c84["2"], dy=3.81)

    # TMP118
    u19 = sh.add_sym("reg-v1:TMP118MBIYMSR", "U19", "TMP118MBIYMSR", 140, 365, footprint="reg-v1:TI_PicoStar-4_YMS0004A",
                     mpn="TMP118MBIYMSR", ref_offset=(-7.62, -12.7), val_offset=(-7.62, 12.7))
    sh.wire(u19["A1"][0], u19["A1"][1], u19["A1"][0], u19["A1"][1] - 5.08)
    sh.label("+3V3_HK", u19["A1"][0], u19["A1"][1] - 5.08, angle=90, justify="left")
    wire_to_gnd(sh, u19["A2"], dy=5.08)
    stub_label(sh, u19["B1"], "SDA", "left", 7.62)
    stub_label(sh, u19["B2"], "SCL", "left", 7.62)
    c61 = sh.add_sym("Device:C", "C61", "10nF", 158.75, 365, footprint=C04, mpn="CL05B103KB5NNNC",
                     ref_offset=(2.8, -1.5), val_offset=(2.8, 1.5))
    sh.wire(158.75, c61["1"][1], 158.75, c61["1"][1] - 5.08)
    sh.label("+3V3_HK", 158.75, c61["1"][1] - 5.08, angle=90, justify="left")
    wire_to_gnd(sh, c61["2"], dy=3.81)
    sh.text("TMP118MBIYMSR: I2C 0x49, 48-bit unique ID = module serial.\nC61 10 nF per TI. Stencil + reflow only.\nPlace near D3, shielded from light.", 20, 360, size=1.15)

    # ADS1115
    u20 = sh.add_sym("Analog_ADC:ADS1115IDGS", "U20", "ADS1115IDGSR", 300, 360, footprint="Package_SO:VSSOP-10_3x3mm_P0.5mm",
                     mpn="ADS1115IDGSR", ref_offset=(0, -16.5), val_offset=(0, 15.5))
    sh.wire(u20["8"][0], u20["8"][1], u20["8"][0], u20["8"][1] - 3.81)
    sh.label("+3V3_HK", u20["8"][0], u20["8"][1] - 3.81, angle=90, justify="left")
    wire_to_gnd(sh, u20["3"], dy=5.08)
    c85 = sh.add_sym("Device:C", "C85", "100nF", 280, 340, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(2.8, -1.5), val_offset=(2.8, 1.5))
    sh.wire(280, c85["1"][1], 280, c85["1"][1] - 5.08)
    sh.label("+3V3_HK", 280, c85["1"][1] - 5.08, angle=90, justify="left")
    wire_to_gnd(sh, c85["2"], dy=3.81)
    stub_label(sh, u20["4"], "ADC_VBIAS", "left", 7.62)
    stub_label(sh, u20["5"], "ADC_ZENER", "left", 7.62)
    stub_label(sh, u20["6"], "+2V8_CHA", "left", 7.62)
    ax, ay = u20["7"]
    sh.wire(ax, ay, ax - 5.08, ay)
    sh.wire(ax - 5.08, ay, ax - 5.08, ay + 3.81)
    sh.add_pwr("GND", ax - 5.08, ay + 3.81)
    stub_label(sh, u20["10"], "SCL", "right", 7.62)
    stub_label(sh, u20["9"], "SDA", "right", 7.62)
    qx, qy = u20["1"]
    sh.wire(qx, qy, qx + 5.08, qy)
    sh.wire(qx + 5.08, qy, qx + 5.08, qy + 3.81)
    sh.add_pwr("GND", qx + 5.08, qy + 3.81)
    sh.nc(*u20["2"])
    sh.text("ADS1115IDGSR: ADDR to GND -> I2C address 0x48 (TMP118 is 0x49).\nSingle-ended, PGA +/-4.096 V (LSB 125 uV), 128 SPS.\nAIN0 = 12 V bias / 6 (R30/R31) ~ 2.0 V\nAIN1 = Zener node x 0.2034 (R86/R87) ~ 2.03 V\nAIN2 = +2V8_CHA\nAIN3 = GND -> module type A (reads < 0.5 V)\nALERT/RDY not used. Place outside the analog shield can.", 340, 345, size=1.15)

    # GND test point
    tp15 = sh.add_sym("Connector:TestPoint", "TP15", "TP_GND", 439.42, 350, footprint=FP_TP, mpn="5015",
                      ref_offset=(3.5, -1.5), val_offset=(3.5, 1.5))
    sh.wire(tp15["1"][0], tp15["1"][1], tp15["1"][0], tp15["1"][1] + 5.08)
    sh.add_pwr("GND", tp15["1"][0], tp15["1"][1] + 5.08)
    # test point pin is at top of symbol? check later

    from mod_cha_layout import tidy_fields
    tidy_fields(sh)

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print("Generated", sh.filename)


if __name__ == "__main__":
    build()
