#!/usr/bin/env python3
"""REG v2 Channel B module (photodiode shot noise), single root sheet."""
import os
from sheet_mod_chb_common import *

R = FP_R0402
C = FP_C0402


def build():
    sh = ModSheet("mod-chb.kicad_sch", "REG v2 Channel B module", ROOT_UUID, ROOT_UUID, 1,
                  project_name="mod-chb", custom_lib_paths=CUSTOM_LIBS, is_root=True, paper="A2")

    # ---------------- frames ----------------
    sh.rect(15, 15, 200, 124)
    sh.text("1. MODULE CONNECTOR J1 (BHR-12-VUA), +3V3 HOUSEKEEPING FILTER, CH_EN INVERSION", 17, 19.5, size=1.4, bold=True)
    sh.rect(205, 15, 578, 124)
    sh.text("2. TWO LOCAL LP5907-2.8 LDOs FROM +5V (ANALOG / LED DRIVER, SEPARATE)", 207, 19.5, size=1.4, bold=True)
    sh.rect(290, 128, 578, 207)
    sh.text("3. HOUSEKEEPING: TMP118 (0x49, SERIAL + TEMP) AND ADS1115 (0x48) ON +3V3_HK", 292, 132.5, size=1.4, bold=True)
    sh.rect(15, 128, 285, 207)
    sh.text("4. CONSTANT-CURRENT 850 nm LED DRIVER (SFH 4550, 10 mA) ON +2V8_LED", 17, 132.5, size=1.4, bold=True)
    sh.rect(15, 212, 578, 345)
    sh.text("5. SFH 213 PIN PHOTODIODE -> TIA (OPA356) -> 2x OPA356 POST-AMP -> TLV3501 -> 33R -> RNG_OUT", 17, 216.5, size=1.4, bold=True)

    # ================= 1. Connector =================
    j1 = sh.add_sym("Connector_Generic:Conn_02x06_Odd_Even", "J1", "BHR-12-VUA", 45, 45,
                    footprint="Connector_IDC:IDC-Header_2x06_P2.54mm_Vertical", mpn="BHR-12-VUA",
                    ref_offset=(0, -11), val_offset=(0, 12))
    sh.nc(*j1["1"])
    for p in ("2", "4", "6", "8", "12"):
        x, y = j1[p]
        sh.wire(x, y, x + 5.08, y)
        sh.add_pwr("GND", x + 5.08, y, angle=90)
    pwr(sh, "+5V", j1["3"], dy=0) if False else None
    lab(sh, "+5V", j1["3"], side="left", dx=7.62)
    lab(sh, "+3V3", j1["5"], side="left", dx=7.62)
    lab(sh, "RNG_OUT", j1["7"], side="left", dx=7.62)
    lab(sh, "CH_EN", j1["9"], side="left", dx=7.62)
    lab(sh, "SCL", j1["11"], side="left", dx=7.62)
    lab(sh, "SDA", j1["10"], side="right", dx=7.62)

    # power flags: rails arrive through passive connector pins
    for i, (nm, xx) in enumerate((("+5V", 100), ("+3V3", 112), ("GND", 124))):
        if nm == "GND":
            sh.add_pwr("GND", xx, 30)
            sh.add_pwr("PWR_FLAG", xx, 25.08)
            sh.wire(xx, 30, xx, 25.08)
        else:
            sh.add_pwr(nm, xx, 25.4)
            sh.add_pwr("PWR_FLAG", xx, 31.75, angle=180)
            sh.wire(xx, 25.4, xx, 31.75)

    # +3V3 ferrite + decoupling -> +3V3_HK
    fb3 = sh.add_sym("Device:FerriteBead", "FB3", "600R@100M", 100, 50, angle=90, footprint=FP_FB0402,
                     mpn=MPN["FB"], ref_offset=(0, -3.5), val_offset=(0, 3.5))
    pwr(sh, "+3V3", fb3["1"], dy=0) if False else None
    x, y = fb3["1"]; sh.wire(x, y, x - 5.08, y); sh.add_pwr("+3V3", x - 5.08, y, angle=270)
    sh.wire(fb3["2"][0], fb3["2"][1], 128, fb3["2"][1])
    c1 = sh.add_sym("Device:C", "C1", "1uF", 112, 56, footprint=C, mpn=MPN["1uF_in"], ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    sh.wire(112, fb3["2"][1], c1["1"][0], c1["1"][1]); sh.junc(112, fb3["2"][1])
    gnd(sh, c1["2"], dy=3.81)
    c2 = sh.add_sym("Device:C", "C2", "100nF", 120, 56, footprint=C, mpn=MPN["100nF"], ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    sh.wire(120, fb3["2"][1], c2["1"][0], c2["1"][1]); sh.junc(120, fb3["2"][1])
    gnd(sh, c2["2"], dy=3.81)
    sh.label("+3V3_HK", 124, fb3["2"][1])
    fx, fy = 128, fb3["2"][1]
    sh.add_pwr("PWR_FLAG", fx, fy - 5.08)
    sh.wire(fx, fy, fx, fy - 5.08)

    # CH_EN inversion: 100k pull-down, 1k gate, Q2 BSS138, 100k pull-up to +2V8_CHB
    chx = 40
    sh.wire(27.94, 90, 27.94, 85.09)
    pass
    sh.label("CH_EN", 27.94, 85.09, angle=0, justify="left")
    r1 = sh.add_sym("Device:R", "R1", "100k", 32, 96, footprint=R, mpn="RC0402FR-07100KL", ref_offset=(-6.0, -1.5), val_offset=(-6.0, 1.5))
    sh.wire(32, 90, r1["1"][0], r1["1"][1]); sh.junc(32, 90)
    gnd(sh, r1["2"], dy=3.81)
    r2 = sh.add_sym("Device:R", "R2", "1k", 50, 90, angle=90, footprint=R, mpn="RC0402FR-071KL", ref_offset=(0, -3.0), val_offset=(0, 3.0))
    q2 = sh.add_sym("Transistor_FET:BSS138", "Q2", "BSS138", 68, 90, footprint=FP_SOT23, mpn="BSS138LT1G",
                    ref_offset=(5.5, -2.5), val_offset=(5.5, 2.5))
    sh.wire(27.94, 90, r2["1"][0], 90)
    sh.wire(r2["2"][0], 90, q2["1"][0], q2["1"][1])
    gnd(sh, q2["2"], dy=3.81)
    dx_, dy_ = q2["3"]
    sh.wire(dx_, dy_, dx_, 76)
    r3 = sh.add_sym("Device:R", "R3", "100k", dx_, 72.19, footprint=R, mpn="RC0402FR-07100KL", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(dx_, r3["1"][1], dx_, r3["1"][1] - 3.81)
    sh.label("+2V8_CHB", dx_, r3["1"][1] - 3.81, angle=90, justify="left")
    sh.wire(dx_, 78, 92, 78); sh.junc(dx_, 78)
    sh.label("CHB_SHDN", 92, 78)
    sh.text("CH_EN high (3.3 V) -> Q2 on -> SHDN low -> comparator enabled.\nCH_EN low / unplugged / RP2040 reset -> 100k pull-down -> SHDN = 2.8 V -> shut down.\nSHDN never sees 3.3 V (TLV3501 SHDN limit = V+ + 0.3 V).", 20, 112, size=1.1)
    sh.text('J1 pin 1 = VPACK (15-21 V): NOT CONNECTED on Channel B.\nPinout: module-interface.md section 1.\nI2C pull-ups (4.7k to +3V3): main board only.\nRNG_OUT pull-down (100k): main board only.\nCable: 12-way 1.27 mm IDC ribbon, FCS-12-SG sockets,\n<= 300 mm.', 88, 90, size=1.15)

    # ================= 2. LDOs =================
    sh.begin(40 * 1.27, 0)
    def ldo(ref, fbref, cin, cout, y, rail, fb_x=180):
        fb = sh.add_sym("Device:FerriteBead", "FB" + fbref, "600R@100M", fb_x, y, angle=90, footprint=FP_FB0402,
                        mpn=MPN["FB"], ref_offset=(0, -3.5), val_offset=(0, 3.5))
        x, yy = fb["1"]; sh.wire(x, yy, x - 5.08, yy); sh.add_pwr("+5V", x - 5.08, yy, angle=270)
        u = sh.add_sym("Regulator_Linear:LP5907MFX-2.8", ref, "LP5907MFX-2.8", 215, y + 2.54,
                       footprint=FP_SOT23_5, mpn="LP5907MFX-2.8/NOPB", ref_offset=(0, -10), val_offset=(0, 11))
        sh.wire_pts([fb["2"], (200, fb["2"][1]), u["1"]])
        sh.wire_pts([(200, u["1"][1]), (200, u["3"][1]), u["3"]])
        sh.junc(200, u["1"][1])
        gnd(sh, u["2"], dy=5.08)
        sh.nc(*u["4"])
        ci = sh.add_sym("Device:C", cin, "1uF", 192, y + 10, footprint=C, mpn=MPN["1uF_in"], ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
        sh.wire(192, fb["2"][1], ci["1"][0], ci["1"][1]); sh.junc(192, fb["2"][1])
        gnd(sh, ci["2"], dy=3.81)
        sh.add_pwr("PWR_FLAG", 192, y - 5.08)
        sh.wire(192, y, 192, y - 5.08)
        co = sh.add_sym("Device:C", cout, "10uF", 236, y + 10, footprint=FP_C0805, mpn=MPN["10uF"], ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
        sh.wire(u["5"][0], u["5"][1], 236.22, u["5"][1])
        sh.wire(236, u["5"][1], co["1"][0], co["1"][1]); sh.junc(236, u["5"][1])
        gnd(sh, co["2"], dy=3.81)
        sh.label(rail, 236.22, u["5"][1])
        return u

    ldo("U1", "1", "C3", "C4", 36, "+2V8_CHB")
    ldo("U2", "2", "C5", "C6", 62, "+2V8_LED")
    sh.text("U1: TIA, post-amps, comparator, references.\nU2: LED constant-current driver only.\nSeparate LDOs keep LED current noise out of the analog rail.", 262, 40, size=1.1)

    sh.end()
    # rail test points
    sh.begin(110 * 1.27, 0)
    for i, (ref, nm, rail) in enumerate((("TP5", "TP_5V", "+5V"), ("TP6", "TP_3V3_HK", "+3V3_HK"),
                                         ("TP7", "TP_2V8_CHB", "+2V8_CHB"), ("TP8", "TP_2V8_LED", "+2V8_LED"))):
        xx = 320 + i * 20
        if rail == "+5V":
            sh.add_pwr("+5V", xx, 52)
        else:
            sh.wire(xx, 52, xx, 55); sh.label(rail, xx, 55, angle=270, justify="right")
        sh.wire(xx, 52, xx, 46)
        sh.add_sym("Connector:TestPoint", ref, nm, xx, 46, footprint=FP_TP, mpn="5015", ref_offset=(0, -3.5), val_offset=(0, -1.5))
    gx = 320 + 4 * 20
    sh.add_pwr("GND", gx, 58)
    sh.wire(gx, 58, gx, 46)
    sh.add_sym("Connector:TestPoint", "TP9", "TP_GND", gx, 46, footprint=FP_TP, mpn="5015", ref_offset=(0, -3.5), val_offset=(0, -1.5))

    sh.end()
    # shield can
    sh.begin(40 * 1.27, 0)
    sc = sh.add_sym("Mechanical:Housing_Pad", "SH1", "SHIELD CAN", 262, 66, footprint="reg-v1:Masach_MS548-10S",
                    mpn="MS548-10S", ref_offset=(5, -2), val_offset=(5, 2))
    gnd(sh, sc["1"], dy=5.08)
    sh.text('SH1: Masach MS548-10S, 54.8 x 40.8 x 11.0 mm, one-piece.\nCovers the optical barrel, TIA and analog stages.\nShield can on module GND only. One ground path to main:\nJ1 ground pins. Nylon standoffs (interface spec section 8).', 275, 62, size=1.15)

    sh.end()
    # ================= 3. Housekeeping =================
    sh.begin(110 * 1.27, 36 * 1.27)
    u8 = sh.add_sym("reg-v1:TMP118MBIYMSR", "U8", "TMP118MBIYMSR", 185, 118, footprint="reg-v1:TI_PicoStar-4_YMS0004A",
                    mpn="TMP118MBIYMSR", ref_offset=(0, -14), val_offset=(0, 15))
    sh.wire(u8["A1"][0], u8["A1"][1], u8["A1"][0], u8["A1"][1] - 5.08)
    sh.label("+3V3_HK", u8["A1"][0], u8["A1"][1] - 5.08, angle=90, justify="left")
    gnd(sh, u8["A2"], dy=5.08)
    lab(sh, "SDA", u8["B1"], side="left", dx=10.16)
    lab(sh, "SCL", u8["B2"], side="left", dx=10.16)
    c7 = sh.add_sym("Device:C", "C7", "10nF X7R 50V", 205, 118, footprint=C, mpn=MPN["10nF"], ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    sh.wire(205, c7["1"][1], 205, c7["1"][1] - 3.81)
    sh.label("+3V3_HK", 205, c7["1"][1] - 3.81, angle=90, justify="left")
    gnd(sh, c7["2"], dy=3.81)
    sh.text('TMP118MBIYMSR: I2C 0x49, 48-bit unique ID = module serial.\nStencil + reflow (0.3 mm pitch). Place near TIA U4,\nshielded from the LED light.', 168, 141, size=1.15)

    u9 = sh.add_sym("Analog_ADC:ADS1115IDGS", "U9", "ADS1115IDGSR", 300, 116, footprint="Package_SO:VSSOP-10_3x3mm_P0.5mm",
                    mpn="ADS1115IDGSR", ref_offset=(0, -16), val_offset=(0, 14))
    sh.wire(u9["8"][0], u9["8"][1], u9["8"][0], u9["8"][1] - 3.81)
    sh.label("+3V3_HK", u9["8"][0], u9["8"][1] - 3.81, angle=90, justify="left")
    gnd(sh, u9["3"], dy=5.08)
    c8 = sh.add_sym("Device:C", "C8", "100nF", 318, 100, footprint=C, mpn=MPN["100nF"], ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    sh.wire(318, c8["1"][1], 318, c8["1"][1] - 3.81)
    sh.label("+3V3_HK", 318, c8["1"][1] - 3.81, angle=90, justify="left")
    gnd(sh, c8["2"], dy=3.81)
    lab(sh, "SCL", u9["10"], side="right", dx=7.62)
    lab(sh, "SDA", u9["9"], side="right", dx=7.62)
    sh.nc(*u9["2"])  # ALERT/RDY unused
    x, y = u9["1"]; sh.wire(x, y, x + 5.08, y); sh.add_pwr("GND", x + 5.08, y, angle=90)  # ADDR -> GND = 0x48
    lab(sh, "ADC_ILED", u9["4"], side="left", dx=10.16)
    lab(sh, "ADC_TIA", u9["5"], side="left", dx=10.16)
    lab(sh, "ADC_2V8", u9["6"], side="left", dx=10.16)
    x, y = u9["7"]
    sh.wire(x, y, x - 7.62, y)
    sh.label("+3V3_HK", x - 7.62, y, angle=0, justify="right")

    sh.end()
    # AIN1: TIA DC through 100k / 100nF (no divider)
    sh.begin(130 * 1.27, 16 * 1.27)
    r4 = sh.add_sym("Device:R", "R4", "100k", 345, 128, angle=90, footprint=R, mpn="RC0402FR-07100KL", ref_offset=(0, -3.0), val_offset=(0, 3.0))
    lab(sh, "TIA_OUT", r4["1"], side="left", dx=6.35)
    sh.wire(r4["2"][0], r4["2"][1], 362, r4["2"][1])
    c9 = sh.add_sym("Device:C", "C9", "100nF", 358, 133.5, footprint=C, mpn=MPN["100nF"], ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    sh.wire(358, r4["2"][1], c9["1"][0], c9["1"][1]); sh.junc(358, r4["2"][1])
    gnd(sh, c9["2"], dy=3.81)
    sh.label("ADC_TIA", 362, r4["2"][1])
    # AIN2: local +2V8_CHB through 10k / 100nF
    r5 = sh.add_sym("Device:R", "R5", "10k", 345, 142, angle=90, footprint=R, mpn="RC0402FR-0710KL", ref_offset=(0, -3.0), val_offset=(0, 3.0))
    lab(sh, "+2V8_CHB", r5["1"], side="left", dx=6.35)
    sh.wire(r5["2"][0], r5["2"][1], 362, r5["2"][1])
    c10 = sh.add_sym("Device:C", "C10", "100nF", 356, 147.5, footprint=C, mpn=MPN["100nF"], ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    sh.wire(356, r5["2"][1], c10["1"][0], c10["1"][1]); sh.junc(356, r5["2"][1])
    gnd(sh, c10["2"], dy=3.81)
    sh.label("ADC_2V8", 362, r5["2"][1])
    sh.end()
    sh.begin(110 * 1.27, 36 * 1.27)
    sh.text('ADS1115: ADDR = GND -> 0x48. PGA +/-4.096 V, single-ended, 128 SPS.\nAIN0 LED sense (~0.50 V), AIN1 TIA DC (~2.41 V, direct),\nAIN2 +2V8_CHB, AIN3 = +3V3_HK -> type B.', 168, 150, size=1.15)

    sh.end()
    # ================= 4. LED driver =================
    r46 = sh.add_sym("Device:R", "R6", "36k 0.1%", 40, 156, footprint=R, mpn="RT0402BRD0736KL", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    rv2 = sh.add_sym("Device:R_Potentiometer", "RV1", "10k CAL", 40, 168, footprint=FP_POT, mpn="3224W-1-103E", ref_offset=(-9.0, -1.5), val_offset=(-9.0, 1.5))
    r47 = sh.add_sym("Device:R", "R7", "2.2k 0.1%", 40, 180, footprint=R, mpn="RT0402BRD072K2L", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(40, r46["1"][1] - 5.08, 40, r46["1"][1])
    sh.label("+2V8_LED", 40, r46["1"][1] - 5.08, angle=90, justify="left")
    sh.wire(r46["2"][0], r46["2"][1], rv2["1"][0], rv2["1"][1])
    sh.wire(rv2["3"][0], rv2["3"][1], r47["1"][0], r47["1"][1])
    gnd(sh, r47["2"])
    c50 = sh.add_sym("Device:C", "C11", "10uF", 58, 178, footprint=FP_C0805, mpn=MPN["10uF"], ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(rv2["2"][0], rv2["2"][1], 84, rv2["2"][1])
    sh.wire(58, rv2["2"][1], c50["1"][0], c50["1"][1]); sh.junc(58, rv2["2"][1])
    gnd(sh, c50["2"], dy=3.81)

    u14 = sh.add_sym("Amplifier_Operational:OPA376xxD", "U3", "OPA376", 100, 170.18,
                     footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", mpn="OPA376AIDR", ref_offset=(0, -11), val_offset=(0, 12))
    sh.wire(84, rv2["2"][1], u14["3"][0], u14["3"][1])
    sh.wire(u14["7"][0], u14["7"][1], u14["7"][0], u14["7"][1] - 5.08)
    sh.label("+2V8_LED", u14["7"][0], u14["7"][1] - 5.08, angle=90, justify="left")
    gnd(sh, u14["4"], dy=5.08)
    c12 = sh.add_sym("Device:C", "C12", "100nF", 118, 150, footprint=C, mpn=MPN["100nF"], ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    sh.wire(118, c12["1"][1], 118, c12["1"][1] - 3.81)
    sh.label("+2V8_LED", 118, c12["1"][1] - 3.81, angle=90, justify="left")
    gnd(sh, c12["2"], dy=3.81)

    r48 = sh.add_sym("Device:R", "R8", "100R", 122, u14["6"][1], angle=90, footprint=R, mpn="RC0402FR-07100RL", ref_offset=(0, -3.0), val_offset=(0, 3.0))
    sh.wire(u14["6"][0], u14["6"][1], r48["1"][0], r48["1"][1])
    q1 = sh.add_sym("Transistor_FET:BSS138", "Q1", "BSS138", 142, u14["6"][1], footprint=FP_SOT23, mpn="BSS138LT1G",
                    ref_offset=(5.5, -2.5), val_offset=(5.5, 2.5))
    sh.wire(r48["2"][0], r48["2"][1], q1["1"][0], q1["1"][1])
    d4 = sh.add_sym("Device:LED", "D1", "SFH4550 (850nm)", q1["3"][0], 150, angle=90,
                    footprint="LED_THT:LED_D5.0mm_IRBlack", mpn="SFH 4550", ref_offset=(5.5, -2.0), val_offset=(5.5, 2.0))
    sh.wire(d4["2"][0], d4["2"][1] - 5.08, d4["2"][0], d4["2"][1])
    sh.label("+2V8_LED", d4["2"][0], d4["2"][1] - 5.08, angle=90, justify="left")
    sh.wire(d4["1"][0], d4["1"][1], q1["3"][0], q1["3"][1])
    r49 = sh.add_sym("Device:R", "R9", "49.9R 0.1%", q1["2"][0], 184, footprint=R, mpn="RT0402BRD0749R9L", ref_offset=(-3.5, -1.5), val_offset=(-3.5, 1.5))
    sh.wire(q1["2"][0], q1["2"][1], r49["1"][0], r49["1"][1])
    gnd(sh, r49["2"])
    sense_y = 176
    sh.junc(q1["2"][0], sense_y)
    sh.wire_pts([(q1["2"][0], sense_y), (q1["2"][0] + 3.81, sense_y)])
    fb_x = q1["2"][0] + 3.81
    sh.junc(q1["2"][0], sense_y)
    sh.wire_pts([(fb_x, sense_y), (fb_x, 192), (86, 192), (86, u14["2"][1]), u14["2"]])
    r50 = sh.add_sym("Device:R", "R10", "10k", 168, sense_y, angle=90, footprint=R, mpn="RC0402FR-0710KL", ref_offset=(0, -3.0), val_offset=(0, 3.0))
    sh.wire(q1["2"][0], sense_y, r50["1"][0], r50["1"][1])
    sh.wire(r50["2"][0], sense_y, 200, sense_y)
    c51 = sh.add_sym("Device:C", "C13", "100nF", 186, sense_y + 10.16, footprint=C, mpn=MPN["100nF"], ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    sh.wire(186, sense_y, c51["1"][0], c51["1"][1]); sh.junc(186, sense_y)
    gnd(sh, c51["2"], dy=3.81)
    tp(sh, "TP4", "TP_ILED", (194, sense_y), dy=-8.89); sh.junc(194, sense_y)
    sh.label("ADC_ILED", 200, sense_y)
    sh.text('I_LED = V_set / 49.9R; 0.500 V sense = 10.0 mA.\nRV1 sweeps I_LED for the section 8.1 linearity test.\nLED driver is NOT switched by CH_EN (runs whenever +5V is on).', 220, 146, size=1.15)
    sh.text('LIGHT-TIGHT HOUSING: mount D1 (SFH 4550) and D2 (SFH 213)\ncoaxially in a rigid, light-tight black-anodized aluminium\nbarrel, ~15-25 mm apart, with a fixed aperture baffle.\nBarrel and module shield exclude ambient light; keep the\nTMP118 out of the LED beam.', 220, 158, size=1.15)

    # ================= 5. Signal chain =================
    sh.begin(20 * 1.27, 8 * 1.27)
    # mid-rail VREF_CHB = 1.40 V
    r51 = sh.add_sym("Device:R", "R11", "10k 0.1%", 28, 240, footprint=R, mpn="RT0402BRD0710KL", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    r52 = sh.add_sym("Device:R", "R12", "10k 0.1%", 28, 258, footprint=R, mpn="RT0402BRD0710KL", ref_offset=(-3.2, -1.5), val_offset=(-3.2, 1.5))
    sh.wire(28, r51["1"][1] - 5.08, 28, r51["1"][1])
    sh.label("+2V8_CHB", 28, r51["1"][1] - 5.08, angle=90, justify="left")
    sh.wire(r51["2"][0], r51["2"][1], r52["1"][0], r52["1"][1])
    gnd(sh, r52["2"])
    vref_b = (r51["2"][1] + r52["1"][1]) / 2
    sh.wire(28, vref_b, 48, vref_b); sh.junc(28, vref_b)
    c52 = sh.add_sym("Device:C", "C14", "10uF", 42, vref_b + 10.16, footprint=FP_C0805, mpn=MPN["10uF"], ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(42, vref_b, c52["1"][0], c52["1"][1]); sh.junc(42, vref_b)
    gnd(sh, c52["2"])
    sh.label("VREF_CHB", 48, vref_b, angle=90, justify="left")

    # PD bias 0.60 V
    r53 = sh.add_sym("Device:R", "R13", "36.5k 0.1%", 64, 230, footprint=R, mpn="RT0402BRD0736K5L", ref_offset=(-8.0, -1.5), val_offset=(-8.0, 1.5))
    r54 = sh.add_sym("Device:R", "R14", "10k 0.1%", 64, 248, footprint=R, mpn="RT0402BRD0710KL", ref_offset=(-8.0, -1.5), val_offset=(-8.0, 1.5))
    sh.wire(64, r53["1"][1] - 5.08, 64, r53["1"][1])
    sh.label("+2V8_CHB", 64, r53["1"][1] - 5.08, angle=90, justify="left")
    sh.wire(r53["2"][0], r53["2"][1], r54["1"][0], r54["1"][1])
    gnd(sh, r54["2"])
    vpd_y = (r53["2"][1] + r54["1"][1]) / 2
    sh.junc(64, vpd_y)
    c53 = sh.add_sym("Device:C", "C15", "10uF", 74, vpd_y + 10.16, footprint=FP_C0805, mpn=MPN["10uF"], ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(64, vpd_y, 80, vpd_y)
    sh.wire(74, vpd_y, c53["1"][0], c53["1"][1]); sh.junc(74, vpd_y)
    gnd(sh, c53["2"])

    d5 = sh.add_sym("Device:D_Photo", "D2", "SFH213 (PIN)", 70, 297, angle=270,
                    footprint="LED_THT:LED_D5.0mm_Clear", mpn="SFH 213", ref_offset=(5.0, -2.0), val_offset=(5.0, 2.0))
    gnd(sh, d5["2"], dy=5.08)

    u15 = sh.add_sym("Amplifier_Operational:OPA356xxDBV", "U4", "OPA356 (TIA)", 96, vpd_y + 2.54,
                     footprint=FP_SOT23_5, mpn="OPA356AIDBVR", ref_offset=(0, -11), val_offset=(0, 12))
    sh.wire(80, vpd_y, u15["3"][0], u15["3"][1])
    kx, ky = d5["1"]
    iy = u15["4"][1]
    sh.wire_pts([(kx, ky), (kx, 284), (84, 284), (84, 274)])
    sh.wire_pts([(84, iy), u15["4"]])
    sh.wire(u15["5"][0], u15["5"][1], u15["5"][0], u15["5"][1] - 5.08)
    sh.label("+2V8_CHB", u15["5"][0], u15["5"][1] - 5.08, angle=90, justify="left")
    gnd(sh, u15["2"], dy=5.08)
    r55 = sh.add_sym("Device:R", "R15", "3.01k 0.1%", 96, 264, angle=90, footprint=R, mpn="RT0402BRD073K01L", ref_offset=(0, -3.0), val_offset=(0, 3.0))
    c54 = sh.add_sym("Device:C", "C16", "2.2pF C0G", 96, 274, angle=90, footprint=C, mpn=MPN["2.2pF"], ref_offset=(0, -3.0), val_offset=(0, 3.0))
    sh.wire_pts([(84, u15["4"][1]), (84, 274), c54["1"]]); sh.junc(84, u15["4"][1])
    sh.wire(84, 264, r55["1"][0], r55["1"][1]); sh.junc(84, 264)
    sh.wire_pts([u15["1"], (112, u15["1"][1]), (112, 274), c54["2"]])
    sh.wire(112, 264, r55["2"][0], r55["2"][1]); sh.junc(112, 264)
    tia_y = u15["1"][1]
    sh.wire(112, tia_y, 126, tia_y); sh.junc(112, tia_y)
    tp(sh, "TP1", "TP_CHB_TIA", (118, tia_y), dy=-10.16); sh.junc(118, tia_y)
    sh.wire(125, tia_y, 125, tia_y + 7.62)
    sh.junc(125, tia_y)
    sh.label("TIA_OUT", 125, tia_y + 7.62, angle=270, justify="right")

    # stage 2
    c55 = sh.add_sym("Device:C", "C17", "1uF FILM", 132, tia_y, angle=90, footprint=FP_FILM, mpn=MPN["1uF_film"], ref_offset=(0, -3.8), val_offset=(0, 3.8))
    sh.wire(126, tia_y, c55["1"][0], c55["1"][1])
    sh.wire(c55["2"][0], tia_y, 156, tia_y)
    r56 = sh.add_sym("Device:R", "R16", "100k", 148, tia_y + 12.7, footprint=R, mpn="RC0402FR-07100KL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(148, tia_y, r56["1"][0], r56["1"][1]); sh.junc(148, tia_y)
    sh.wire(148, r56["2"][1], 148, r56["2"][1] + 5.08)
    sh.label("VREF_CHB", 148, r56["2"][1] + 5.08, angle=270, justify="right")
    u16 = sh.add_sym("Amplifier_Operational:OPA356xxDBV", "U5", "OPA356", 174, tia_y + 2.54,
                     footprint=FP_SOT23_5, mpn="OPA356AIDBVR", ref_offset=(0, -11), val_offset=(0, 12))
    sh.wire(156, tia_y, u16["3"][0], u16["3"][1])
    sh.wire(u16["5"][0], u16["5"][1], u16["5"][0], u16["5"][1] - 5.08)
    sh.label("+2V8_CHB", u16["5"][0], u16["5"][1] - 5.08, angle=90, justify="left")
    gnd(sh, u16["2"], dy=5.08)
    r57 = sh.add_sym("Device:R", "R17", "10k 1%", 174, 264, angle=90, footprint=R, mpn="RC0402FR-0710KL", ref_offset=(0, -3.0), val_offset=(0, 3.0))
    c56 = sh.add_sym("Device:C", "C18", "2.2pF", 174, 274, angle=90, footprint=C, mpn=MPN["2.2pF"], ref_offset=(0, -3.0), val_offset=(0, 3.0))
    sh.wire_pts([u16["4"], (160, u16["4"][1]), (160, 274), c56["1"]])
    sh.wire(160, 264, r57["1"][0], r57["1"][1]); sh.junc(160, 264)
    sh.wire_pts([u16["1"], (192, u16["1"][1]), (192, 274), c56["2"]])
    sh.wire(192, 264, r57["2"][0], r57["2"][1]); sh.junc(192, 264)
    r58 = sh.add_sym("Device:R", "R18", "309R 1%", 160, 284, footprint=R, mpn="RC0402FR-07309RL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    c57 = sh.add_sym("Device:C", "C19", "1uF FILM", 160, 294, footprint=FP_FILM, mpn=MPN["1uF_film"], ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(160, 274, r58["1"][0], r58["1"][1]); sh.junc(160, 274)
    sh.wire(r58["2"][0], r58["2"][1], c57["1"][0], c57["1"][1])
    sh.wire(160, c57["2"][1], 160, c57["2"][1] + 3.81)
    sh.label("VREF_CHB", 160, c57["2"][1] + 3.81, angle=270, justify="right")
    s3_y = u16["1"][1]

    # stage 3
    c58 = sh.add_sym("Device:C", "C20", "1uF FILM", 206, s3_y, angle=90, footprint=FP_FILM, mpn=MPN["1uF_film"], ref_offset=(0, -3.8), val_offset=(0, 3.8))
    sh.wire(192, s3_y, c58["1"][0], c58["1"][1]); sh.junc(192, s3_y)
    sh.wire(c58["2"][0], s3_y, 232, s3_y)
    r59 = sh.add_sym("Device:R", "R19", "100k", 224, s3_y + 12.7, footprint=R, mpn="RC0402FR-07100KL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(224, s3_y, r59["1"][0], r59["1"][1]); sh.junc(224, s3_y)
    sh.wire(224, r59["2"][1], 224, r59["2"][1] + 5.08)
    sh.label("VREF_CHB", 224, r59["2"][1] + 5.08, angle=270, justify="right")
    u17 = sh.add_sym("Amplifier_Operational:OPA356xxDBV", "U6", "OPA356", 250, s3_y + 2.54,
                     footprint=FP_SOT23_5, mpn="OPA356AIDBVR", ref_offset=(0, -11), val_offset=(0, 12))
    sh.wire(232, s3_y, u17["3"][0], u17["3"][1])
    sh.wire(u17["5"][0], u17["5"][1], u17["5"][0], u17["5"][1] - 5.08)
    sh.label("+2V8_CHB", u17["5"][0], u17["5"][1] - 5.08, angle=90, justify="left")
    gnd(sh, u17["2"], dy=5.08)
    r61 = sh.add_sym("Device:R", "R20", "10k 1%", 250, 264, angle=90, footprint=R, mpn="RC0402FR-0710KL", ref_offset=(0, -3.0), val_offset=(0, 3.0))
    c59 = sh.add_sym("Device:C", "C21", "2.2pF", 250, 274, angle=90, footprint=C, mpn=MPN["2.2pF"], ref_offset=(0, -3.0), val_offset=(0, 3.0))
    sh.wire_pts([u17["4"], (236, u17["4"][1]), (236, 274), c59["1"]])
    sh.wire(236, 264, r61["1"][0], r61["1"][1]); sh.junc(236, 264)
    sh.wire_pts([u17["1"], (268, u17["1"][1]), (268, 274), c59["2"]])
    sh.wire(268, 264, r61["2"][0], r61["2"][1]); sh.junc(268, 264)
    r62 = sh.add_sym("Device:R", "R21", "309R 1%", 236, 284, footprint=R, mpn="RC0402FR-07309RL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    c60 = sh.add_sym("Device:C", "C22", "1uF FILM", 236, 294, footprint=FP_FILM, mpn=MPN["1uF_film"], ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(236, 274, r62["1"][0], r62["1"][1]); sh.junc(236, 274)
    sh.wire(r62["2"][0], r62["2"][1], c60["1"][0], c60["1"][1])
    sh.wire(236, c60["2"][1], 236, c60["2"][1] + 3.81)
    sh.label("VREF_CHB", 236, c60["2"][1] + 3.81, angle=270, justify="right")

    comp_y = u17["1"][1]
    sh.wire(268, comp_y, 326, comp_y); sh.junc(268, comp_y)
    tp(sh, "TP2", "TP_CHB_OUT", (284, comp_y), dy=-10.16); sh.junc(284, comp_y)

    # threshold
    r63 = sh.add_sym("Device:R", "R22", "47k 0.1%", 300, 240, footprint=R, mpn="RT0402BRD0747KL", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    rv3 = sh.add_sym("Device:R_Potentiometer", "RV2", "10k 12-TURN", 300, 254, footprint=FP_POT, mpn="3224W-1-103E", ref_offset=(-10.0, -1.5), val_offset=(-10.0, 1.5))
    r64 = sh.add_sym("Device:R", "R23", "47k 0.1%", 300, 268, footprint=R, mpn="RT0402BRD0747KL", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(300, r63["1"][1] - 5.08, 300, r63["1"][1])
    sh.label("+2V8_CHB", 300, r63["1"][1] - 5.08, angle=90, justify="left")
    sh.wire(r63["2"][0], r63["2"][1], rv3["1"][0], rv3["1"][1])
    sh.wire(rv3["3"][0], rv3["3"][1], r64["1"][0], r64["1"][1])
    gnd(sh, r64["2"])
    c64 = sh.add_sym("Device:C", "C23", "100nF", 314, 264, footprint=C, mpn=MPN["100nF"], ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    sh.wire(rv3["2"][0], rv3["2"][1], 322, rv3["2"][1])
    sh.wire(314, rv3["2"][1], c64["1"][0], c64["1"][1]); sh.junc(314, rv3["2"][1])
    gnd(sh, c64["2"])

    u18 = sh.add_sym("Comparator:TLV3501AIDBV", "U7", "TLV3501AIDBV", 342, comp_y + 2.54,
                     footprint=FP_SOT23_6, mpn="TLV3501AIDBVR", ref_offset=(0, -12), val_offset=(12, 12))
    sh.wire(326, comp_y, u18["3"][0], u18["3"][1])
    sh.wire_pts([(322, rv3["2"][1]), (322, u18["1"][1]), u18["1"]])
    sh.wire(u18["4"][0], u18["4"][1], u18["4"][0], u18["4"][1] - 5.08)
    sh.label("+2V8_CHB", u18["4"][0], u18["4"][1] - 5.08, angle=90, justify="left")
    gnd(sh, u18["2"], dy=7.62)
    x, y = u18["6"]
    sh.wire(x, y, x, y + 6.35)
    sh.label("CHB_SHDN", x, y + 6.35, angle=270, justify="right")

    r66 = sh.add_sym("Device:R", "R24", "33R", 364, u18["5"][1], angle=90, footprint=R, mpn="RC0402FR-0733RL", ref_offset=(0, -3.0), val_offset=(0, 3.0))
    sh.wire(u18["5"][0], u18["5"][1], r66["1"][0], r66["1"][1])
    sh.wire(r66["2"][0], u18["5"][1], 384, u18["5"][1])
    tp(sh, "TP3", "TP_CHB_BIT", (356, u18["5"][1]), dy=-8.89); sh.junc(356, u18["5"][1])
    sh.label("RNG_OUT", 384, u18["5"][1])

    sh.text('TIA: Rf 3.01k || Cf 2.2pF. V_TIA_DC = 0.60 V + I_ph x 3.01k = 2.41 V at I_ph = 600 uA (logged on ADS1115 AIN1).\nPost-amp: 2 x 33.4 = 1113x, AC-coupled through 1 uF film, ~115 mVrms at the comparator.\nLinearity test (spec 8.1): sweep RV1, I_ph = (V_TP1 - 0.60 V) / 3.01k, check V_rms^2 at TP2 scales with I_ph.', 20, 320, size=1.15)

    sh.end()

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print("Generated", sh.filename)


if __name__ == "__main__":
    build()
