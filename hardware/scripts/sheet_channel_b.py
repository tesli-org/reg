#!/usr/bin/env python3
"""Sheet 6: Channel B — Photodiode Shot Noise (SFH 4550 850nm LED + OPA376 CC Driver + SFH 213 PIN PD),
OPA356 Transimpedance Amplifier (>10 dB shot-noise dominance), 2-Stage Post-Amp, and TLV3501 Comparator."""

import os
from kicad_gen import Sheet
from sheets_common import *

def build_channel_b():
    sh = Sheet("channel_b.kicad_sch", "REG v1b — Channel B: Shot Noise TIA & Comparator",
               UUIDS["channel_b"], UUIDS["root"], page_num=6, custom_lib_paths=CUSTOM_LIBS)

    # Section frames
    sh.rect(18, 18, 180, 122)
    sh.text("1. DEDICATED CH B LDOs (+2V8_CHB ANALOG & +2V8_LED DRIVER)", 21, 23, size=1.5, bold=True)

    sh.rect(188, 18, 400, 122)
    sh.text("2. CONSTANT-CURRENT 850nm LED DRIVER (SFH 4550, 10 mA) & ILED SENSE", 191, 23, size=1.5, bold=True)

    sh.rect(18, 132, 400, 272)
    sh.text("3. LIGHT-TIGHT PIN PHOTODIODE (SFH 213) -> TIA (OPA356) -> 2-STAGE AMP -> COMPARATOR (TLV3501)", 21, 137, size=1.5, bold=True)

    # === 1. Two Separate Dedicated LDOs for Channel B ===
    # 1a. U12: +2V8_CHB (TIA, post-amps, comparator)
    fb4 = sh.add_sym("Device:FerriteBead", "FB4", "600R@100M", 38, 52, angle=90,
                     footprint=FP_FB0603, mpn="BLM18PG601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    wire_to_pwr(sh, "+5V", fb4["1"], dy=-7.62)
    u12 = sh.add_sym("Regulator_Linear:LP5907MFX-2.8", "U12", "LP5907MFX-2.8", 74, 54.54,
                     footprint=FP_SOT23_5, mpn="LP5907MFX-2.8/NOPB", ref_offset=(0, -10), val_offset=(0, 11))
    sh.wire_pts([fb4["2"], (58, fb4["2"][1]), u12["1"]])
    sh.wire_pts([(58, u12["1"][1]), (58, u12["3"][1]), u12["3"]])
    sh.junc(58, u12["1"][1])
    wire_to_gnd(sh, u12["2"], dy=5.08)
    sh.nc(*u12["4"])
    c46 = sh.add_sym("Device:C", "C46", "1uF", 50, 64, footprint=FP_C0603, mpn="CL10A105KB8NNNC", ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    sh.wire(50, fb4["2"][1], c46["1"][0], c46["1"][1])
    sh.junc(50, fb4["2"][1])
    sh.add_pwr("PWR_FLAG", 50, fb4["2"][1] - 5.08)
    sh.wire(50, fb4["2"][1], 50, fb4["2"][1] - 5.08)
    wire_to_gnd(sh, c46["2"], dy=3.81)
    c47 = sh.add_sym("Device:C", "C47", "10uF", 94, 64, footprint=FP_C0805, mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(u12["5"][0], u12["5"][1], 108, u12["5"][1])
    sh.wire(94, u12["5"][1], c47["1"][0], c47["1"][1])
    sh.junc(94, u12["5"][1])
    wire_to_gnd(sh, c47["2"], dy=3.81)
    sh.label("+2V8_CHB", 100, u12["5"][1])

    # 1b. U13: +2V8_LED (separate LDO solely for LED constant-current driver)
    fb5 = sh.add_sym("Device:FerriteBead", "FB5", "600R@100M", 118, 86, angle=90,
                     footprint=FP_FB0603, mpn="BLM18PG601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    wire_to_pwr(sh, "+5V", fb5["1"], dy=-7.62)
    u13 = sh.add_sym("Regulator_Linear:LP5907MFX-2.8", "U13", "LP5907MFX-2.8", 150, 88.54,
                     footprint=FP_SOT23_5, mpn="LP5907MFX-2.8/NOPB", ref_offset=(0, -10), val_offset=(0, 11))
    sh.wire_pts([fb5["2"], (136, fb5["2"][1]), u13["1"]])
    sh.wire_pts([(136, u13["1"][1]), (136, u13["3"][1]), u13["3"]])
    sh.junc(136, u13["1"][1])
    wire_to_gnd(sh, u13["2"], dy=5.08)
    sh.nc(*u13["4"])
    c48 = sh.add_sym("Device:C", "C48", "1uF", 130, 98, footprint=FP_C0603, mpn="CL10A105KB8NNNC", ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    sh.wire(130, fb5["2"][1], c48["1"][0], c48["1"][1])
    sh.junc(130, fb5["2"][1])
    sh.add_pwr("PWR_FLAG", 130, fb5["2"][1] - 5.08)
    sh.wire(130, fb5["2"][1], 130, fb5["2"][1] - 5.08)
    wire_to_gnd(sh, c48["2"], dy=3.81)
    c49 = sh.add_sym("Device:C", "C49", "10uF", 168, 98, footprint=FP_C0805, mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(u13["5"][0], u13["5"][1], 178, u13["5"][1])
    sh.wire(168, u13["5"][1], c49["1"][0], c49["1"][1])
    sh.junc(168, u13["5"][1])
    wire_to_gnd(sh, c49["2"], dy=3.81)
    sh.label("+2V8_LED", 172, u13["5"][1])

    sh.text("ZERO shared circuitry with Ch A.\nSeparate LDOs for TIA vs LED\nprevent LED current noise coupling.", 24, 98, size=1.15)

    # === 2. Constant-Current 850nm LED Driver (SFH 4550, 10 mA nominal) ===
    # Setpoint divider from +2V8_LED: R46 (36k) -> RV2 (10k sweep trimmer for §8.1 linearity test) -> R47 (2.2k)
    r46 = sh.add_sym("Device:R", "R46", "36k 0.1%", 206, 48, footprint=FP_R0603, mpn="ERA-3AEB363V", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    rv2 = sh.add_sym("Device:R_Potentiometer", "RV2", "10k CAL", 206, 66, footprint=FP_POT, mpn="3224W-1-103E", ref_offset=(-9.0, -1.5), val_offset=(-9.0, 1.5))
    r47 = sh.add_sym("Device:R", "R47", "2.2k 0.1%", 206, 84, footprint=FP_R0603, mpn="ERA-3AEB222V", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(206, r46["1"][1] - 5.08, 206, r46["1"][1])
    sh.label("+2V8_LED", 206, r46["1"][1] - 5.08, justify="right")
    sh.wire(r46["2"][0], r46["2"][1], rv2["1"][0], rv2["1"][1])
    sh.wire(rv2["3"][0], rv2["3"][1], r47["1"][0], r47["1"][1])
    wire_to_gnd(sh, r47["2"])

    c50 = sh.add_sym("Device:C", "C50", "10uF", 224, 78, footprint=FP_C0805, mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(rv2["2"][0], rv2["2"][1], 246, rv2["2"][1])
    sh.wire(224, rv2["2"][1], c50["1"][0], c50["1"][1])
    sh.junc(224, rv2["2"][1])
    wire_to_gnd(sh, c50["2"])

    # U14: OPA376 (5 uV offset, 2.2-5.5V) driving Q1 (BSS138) + R48 (49.9R 0.1% sense)
    u14 = sh.add_sym("Amplifier_Operational:OPA376xxD", "U14", "OPA376", 262, 68.54,
                     footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", mpn="OPA376AIDR", ref_offset=(0, -11), val_offset=(0, 12))
    # SOIC-8: 1, 5, 8 NC (unconnected NC pins in the library symbol); 2 -IN, 3 +IN, 4 V-, 6 OUT, 7 V+.
    u14 = {"1": u14["6"], "2": u14["4"], "3": u14["3"], "4": u14["2"], "5": u14["7"]}
    sh.wire(246, rv2["2"][1], u14["3"][0], u14["3"][1])
    sh.wire(u14["5"][0], u14["5"][1], u14["5"][0], u14["5"][1] - 5.08)
    sh.label("+2V8_LED", u14["5"][0], u14["5"][1] - 5.08)
    wire_to_gnd(sh, u14["2"], dy=5.08)

    r48 = sh.add_sym("Device:R", "R48", "100R", 282, u14["1"][1], angle=90, footprint=FP_R0603, mpn="RC0603FR-07100RL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(u14["1"][0], u14["1"][1], r48["1"][0], r48["1"][1])

    q1 = sh.add_sym("Transistor_FET:BSS138", "Q1", "BSS138", 304, u14["1"][1],
                    footprint=FP_SOT23, mpn="BSS138", ref_offset=(5.5, -2.5), val_offset=(5.5, 2.5))
    sh.wire(r48["2"][0], r48["2"][1], q1["1"][0], q1["1"][1])

    # D4: SFH 4550 (850nm IR LED) above Q1 Drain (A on top -> +2V8_LED, K on bottom -> Q1 Drain)
    d4 = sh.add_sym("Device:LED", "D4", "SFH4550 (850nm)", q1["3"][0], 46, angle=90,
                    footprint="LED_THT:LED_D5.0mm_IRBlack", mpn="SFH 4550",
                    ref_offset=(5.5, -2.0), val_offset=(5.5, 2.0))
    sh.wire(d4["2"][0], d4["2"][1] - 5.08, d4["2"][0], d4["2"][1])
    sh.label("+2V8_LED", d4["2"][0], d4["2"][1] - 5.08)
    sh.wire(d4["1"][0], d4["1"][1], q1["3"][0], q1["3"][1])

    # Precision current sense resistor R49 (49.9R 0.1% 25ppm -> 0.500V @ 10.0mA)
    r49 = sh.add_sym("Device:R", "R49", "49.9R 0.1%", q1["2"][0], 88, footprint=FP_R0603, mpn="ERA-3AEB49R9V", ref_offset=(3.5, -1.5), val_offset=(3.5, 1.5))
    sh.wire(q1["2"][0], q1["2"][1], r49["1"][0], r49["1"][1])
    wire_to_gnd(sh, r49["2"])

    # Feedback to U14 (-) + RC low-pass filter to ADC_ILED (RP2040 ADC2)
    sense_y = 78
    sh.junc(q1["2"][0], sense_y)
    sh.wire_pts([(q1["2"][0], sense_y), (q1["2"][0], 108), (248, 108), (248, u14["4"][1]), u14["4"]])

    r50 = sh.add_sym("Device:R", "R50", "10k", 330, sense_y, angle=90, footprint=FP_R0603, mpn="RC0603FR-0710KL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(q1["2"][0], sense_y, r50["1"][0], r50["1"][1])
    sh.wire(r50["2"][0], sense_y, 372, sense_y)
    c51 = sh.add_sym("Device:C", "C51", "100nF", 352, sense_y + 12.7, footprint=FP_C0603, mpn="CL10B104KB8NNNC", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(352, sense_y, c51["1"][0], c51["1"][1])
    sh.junc(352, sense_y)
    wire_to_gnd(sh, c51["2"])
    add_tp(sh, "TP7", "TP_ILED", (362, sense_y), dy=-10.16)
    sh.junc(362, sense_y)
    wire_to_hlabel(sh, "ADC_ILED", (372, sense_y), side="right", shape="output", dx=10.16)

    # === 3. PIN Photodiode (SFH 213) -> TIA (OPA356) -> 2-Stage Amp -> TLV3501 ===
    # Mid-rail bias VREF_CHB = 1.40V (R51=10k, R52=10k, C52=10uF)
    r51 = sh.add_sym("Device:R", "R51", "10k 0.1%", 30, 224, footprint=FP_R0603, mpn="ERA-3AEB103V", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    r52 = sh.add_sym("Device:R", "R52", "10k 0.1%", 30, 242, footprint=FP_R0603, mpn="ERA-3AEB103V", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(30, r51["1"][1] - 5.08, 30, r51["1"][1])
    sh.label("+2V8_CHB", 30, r51["1"][1] - 5.08, justify="right")
    sh.wire(r51["2"][0], r51["2"][1], r52["1"][0], r52["1"][1])
    wire_to_gnd(sh, r52["2"])
    vref_b = (r51["2"][1] + r52["1"][1]) / 2
    sh.wire(30, vref_b, 50, vref_b)
    sh.junc(30, vref_b)
    c52 = sh.add_sym("Device:C", "C52", "10uF", 44, vref_b + 10.16, footprint=FP_C0805, mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(44, vref_b, c52["1"][0], c52["1"][1])
    sh.junc(44, vref_b)
    wire_to_gnd(sh, c52["2"])
    sh.label("VREF_CHB", 50, vref_b)

    # TIA V_BIAS_PD = +0.60V (R53=36.5k, R54=10k -> 0.60V reverse bias on PD, Vout_DC = 0.60 + 0.6mA*3.01k = 2.41V)
    r53 = sh.add_sym("Device:R", "R53", "36.5k 0.1%", 66, 156, footprint=FP_R0603, mpn="ERA-3AEB3652V", ref_offset=(-8.0, -1.5), val_offset=(-8.0, 1.5))
    r54 = sh.add_sym("Device:R", "R54", "10k 0.1%", 66, 174, footprint=FP_R0603, mpn="ERA-3AEB103V", ref_offset=(-8.0, -1.5), val_offset=(-8.0, 1.5))
    sh.wire(66, r53["1"][1] - 5.08, 66, r53["1"][1])
    sh.label("+2V8_CHB", 66, r53["1"][1] - 5.08, justify="right")
    sh.wire(r53["2"][0], r53["2"][1], r54["1"][0], r54["1"][1])
    wire_to_gnd(sh, r54["2"])
    vpd_y = (r53["2"][1] + r54["1"][1]) / 2
    sh.junc(66, vpd_y)
    c53 = sh.add_sym("Device:C", "C53", "10uF", 76, vpd_y + 10.16, footprint=FP_C0805, mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(66, vpd_y, 82, vpd_y)
    sh.wire(76, vpd_y, c53["1"][0], c53["1"][1])
    sh.junc(76, vpd_y)
    wire_to_gnd(sh, c53["2"])

    # PIN Photodiode D5 (SFH 213): K on top -> TIA (-), A on bottom -> GND
    d5 = sh.add_sym("Device:D_Photo", "D5", "SFH213 (PIN)", 40, 186, angle=270,
                    footprint="LED_THT:LED_D5.0mm_Clear", mpn="SFH 213",
                    ref_offset=(5.0, -2.0), val_offset=(5.0, 2.0))
    wire_to_gnd(sh, d5["2"], dy=5.08)

    # U15: OPA356 TIA (Rf = 3.01k 0.1%, Cf = 2.2pF C0G -> Shot SNR > 10.9 dB integrated 0-5 MHz)
    u15 = sh.add_sym("Amplifier_Operational:OPA356xxDBV", "U15", "OPA356 (TIA)", 98, vpd_y + 2.54,
                     footprint=FP_SOT23_5, mpn="OPA356AIDBVR", ref_offset=(0, -11), val_offset=(0, 12))
    sh.wire(82, vpd_y, u15["3"][0], u15["3"][1])
    sh.wire_pts([d5["1"], (40, u15["4"][1]), u15["4"]])
    sh.wire(u15["5"][0], u15["5"][1], u15["5"][0], u15["5"][1] - 5.08)
    sh.label("+2V8_CHB", u15["5"][0], u15["5"][1] - 5.08)
    wire_to_gnd(sh, u15["2"], dy=5.08)

    # TIA feedback Rf (R55 = 3.01k 0.1%) || Cf (C54 = 2.2pF C0G)
    r55 = sh.add_sym("Device:R", "R55", "3.01k 0.1%", 98, 204, angle=90, footprint=FP_R0603, mpn="ERA-3AEB3011V", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    c54 = sh.add_sym("Device:C", "C54", "2.2pF C0G", 98, 216, angle=90, footprint=FP_C0603, mpn="CL10C2R2CB8NNNC", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([(84, u15["4"][1]), (84, 216), c54["1"]])
    sh.junc(84, u15["4"][1])
    sh.wire(84, 204, r55["1"][0], r55["1"][1])
    sh.junc(84, 204)
    sh.wire_pts([u15["1"], (116, u15["1"][1]), (116, 216), c54["2"]])
    sh.wire(116, 204, r55["2"][0], r55["2"][1])
    sh.junc(116, 204)

    tia_y = u15["1"][1]
    add_tp(sh, "TP8", "TP_CHB_TIA", (122, tia_y), dy=-12.7)
    sh.wire(116, tia_y, 128, tia_y)
    sh.junc(116, tia_y)
    sh.junc(122, tia_y)

    # --- Post-TIA Stage 2: AC-Coupled OPA356 (G2 = 1 + 10k/309 = 33.4x) ---
    c55 = sh.add_sym("Device:C", "C55", "1uF", 132, tia_y, angle=90, footprint=FP_C0603, mpn="CL10B105KP8NNNC", ref_offset=(0, -3.8), val_offset=(0, 3.8))
    sh.wire(128, tia_y, c55["1"][0], c55["1"][1])
    sh.wire(c55["2"][0], tia_y, 156, tia_y)
    r56 = sh.add_sym("Device:R", "R56", "100k", 148, tia_y + 12.7, footprint=FP_R0603, mpn="RC0603FR-07100KL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(148, tia_y, r56["1"][0], r56["1"][1])
    sh.junc(148, tia_y)
    sh.wire(148, r56["2"][1], 148, r56["2"][1] + 5.08)
    sh.label("VREF_CHB", 148, r56["2"][1] + 5.08, justify="right")

    u16 = sh.add_sym("Amplifier_Operational:OPA356xxDBV", "U16", "OPA356", 174, tia_y + 2.54,
                     footprint=FP_SOT23_5, mpn="OPA356AIDBVR", ref_offset=(0, -11), val_offset=(0, 12))
    sh.wire(156, tia_y, u16["3"][0], u16["3"][1])
    sh.wire(u16["5"][0], u16["5"][1], u16["5"][0], u16["5"][1] - 5.08)
    sh.label("+2V8_CHB", u16["5"][0], u16["5"][1] - 5.08)
    wire_to_gnd(sh, u16["2"], dy=5.08)

    r57 = sh.add_sym("Device:R", "R57", "10k 1%", 174, 204, angle=90, footprint=FP_R0603, mpn="RC0603FR-0710KL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    c56 = sh.add_sym("Device:C", "C56", "2.2pF", 174, 216, angle=90, footprint=FP_C0603, mpn="CL10C2R2CB8NNNC", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([u16["4"], (160, u16["4"][1]), (160, 216), c56["1"]])
    sh.wire(160, 204, r57["1"][0], r57["1"][1])
    sh.junc(160, 204)
    sh.wire_pts([u16["1"], (192, u16["1"][1]), (192, 216), c56["2"]])
    sh.wire(192, 204, r57["2"][0], r57["2"][1])
    sh.junc(192, 204)

    r58 = sh.add_sym("Device:R", "R58", "309R 1%", 160, 230, footprint=FP_R0603, mpn="RC0603FR-07309RL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    c57 = sh.add_sym("Device:C", "C57", "1uF", 160, 246, footprint=FP_C0603, mpn="CL10B105KP8NNNC", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(160, 216, r58["1"][0], r58["1"][1])
    sh.junc(160, 216)
    sh.wire(r58["2"][0], r58["2"][1], c57["1"][0], c57["1"][1])
    sh.wire(160, c57["2"][1], 160, c57["2"][1] + 5.08)
    sh.label("VREF_CHB", 160, c57["2"][1] + 5.08, justify="right")

    # --- Post-TIA Stage 3: AC-Coupled OPA356 (G3 = 33.4x) -> Total post-TIA G = 1113x (+60.9 dB) ---
    s3_y = u16["1"][1]
    c58 = sh.add_sym("Device:C", "C58", "1uF", 206, s3_y, angle=90, footprint=FP_C0603, mpn="CL10B105KP8NNNC", ref_offset=(0, -3.8), val_offset=(0, 3.8))
    sh.wire(192, s3_y, c58["1"][0], c58["1"][1])
    sh.junc(192, s3_y)
    sh.wire(c58["2"][0], s3_y, 232, s3_y)
    r59 = sh.add_sym("Device:R", "R59", "100k", 224, s3_y + 12.7, footprint=FP_R0603, mpn="RC0603FR-07100KL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(224, s3_y, r59["1"][0], r59["1"][1])
    sh.junc(224, s3_y)
    sh.wire(224, r59["2"][1], 224, r59["2"][1] + 5.08)
    sh.label("VREF_CHB", 224, r59["2"][1] + 5.08, justify="right")

    u17 = sh.add_sym("Amplifier_Operational:OPA356xxDBV", "U17", "OPA356", 250, s3_y + 2.54,
                     footprint=FP_SOT23_5, mpn="OPA356AIDBVR", ref_offset=(0, -11), val_offset=(0, 12))
    sh.wire(232, s3_y, u17["3"][0], u17["3"][1])
    sh.wire(u17["5"][0], u17["5"][1], u17["5"][0], u17["5"][1] - 5.08)
    sh.label("+2V8_CHB", u17["5"][0], u17["5"][1] - 5.08)
    wire_to_gnd(sh, u17["2"], dy=5.08)

    r61 = sh.add_sym("Device:R", "R61", "10k 1%", 250, 206, angle=90, footprint=FP_R0603, mpn="RC0603FR-0710KL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    c59 = sh.add_sym("Device:C", "C59", "2.2pF", 250, 218, angle=90, footprint=FP_C0603, mpn="CL10C2R2CB8NNNC", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([u17["4"], (236, u17["4"][1]), (236, 218), c59["1"]])
    sh.wire(236, 206, r61["1"][0], r61["1"][1])
    sh.junc(236, 206)
    sh.wire_pts([u17["1"], (268, u17["1"][1]), (268, 218), c59["2"]])
    sh.wire(268, 206, r61["2"][0], r61["2"][1])
    sh.junc(268, 206)

    r62 = sh.add_sym("Device:R", "R62", "309R 1%", 236, 232, footprint=FP_R0603, mpn="RC0603FR-07309RL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    c60 = sh.add_sym("Device:C", "C60", "1uF", 236, 248, footprint=FP_C0603, mpn="CL10B105KP8NNNC", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(236, 218, r62["1"][0], r62["1"][1])
    sh.junc(236, 218)
    sh.wire(r62["2"][0], r62["2"][1], c60["1"][0], c60["1"][1])
    sh.wire(236, c60["2"][1], 236, c60["2"][1] + 5.08)
    sh.label("VREF_CHB", 236, c60["2"][1] + 5.08, justify="right")

    comp_b_y = u17["1"][1]
    sh.wire(268, comp_b_y, 326, comp_b_y)
    sh.junc(268, comp_b_y)
    add_tp(sh, "TP9", "TP_CHB_OUT", (284, comp_b_y), dy=-12.7)
    sh.junc(284, comp_b_y)

    # --- Fixed-Threshold Comparator U18 (TLV3501AIDBV) + 12-turn Bourns Trimmer RV3 ---
    r63 = sh.add_sym("Device:R", "R63", "47k 0.1%", 294, 198, footprint=FP_R0603, mpn="ERA-3AEB473V", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    rv3 = sh.add_sym("Device:R_Potentiometer", "RV3", "10k 12-TURN", 294, 216, footprint=FP_POT, mpn="3224W-1-103E", ref_offset=(-10.0, -1.5), val_offset=(-10.0, 1.5))
    r64 = sh.add_sym("Device:R", "R64", "47k 0.1%", 294, 234, footprint=FP_R0603, mpn="ERA-3AEB473V", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(294, r63["1"][1] - 5.08, 294, r63["1"][1])
    sh.label("+2V8_CHB", 294, r63["1"][1] - 5.08, justify="right")
    sh.wire(r63["2"][0], r63["2"][1], rv3["1"][0], rv3["1"][1])
    sh.wire(rv3["3"][0], rv3["3"][1], r64["1"][0], r64["1"][1])
    wire_to_gnd(sh, r64["2"])

    c64 = sh.add_sym("Device:C", "C64", "100nF", 312, 226, footprint=FP_C0603, mpn="CL10B104KB8NNNC", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(rv3["2"][0], rv3["2"][1], 320, rv3["2"][1])
    sh.wire(312, rv3["2"][1], c64["1"][0], c64["1"][1])
    sh.junc(312, rv3["2"][1])
    wire_to_gnd(sh, c64["2"])

    u18 = sh.add_sym("Comparator:TLV3501AIDBV", "U18", "TLV3501AIDBV", 342, comp_b_y + 2.54,
                     footprint=FP_SOT23_6, mpn="TLV3501AIDBVR", ref_offset=(0, -12), val_offset=(0, 14))
    sh.wire(326, comp_b_y, u18["3"][0], u18["3"][1])
    sh.wire_pts([(320, rv3["2"][1]), (320, u18["1"][1]), u18["1"]])
    sh.wire(u18["4"][0], u18["4"][1], u18["4"][0], u18["4"][1] - 5.08)
    sh.label("+2V8_CHB", u18["4"][0], u18["4"][1] - 5.08)
    wire_to_gnd(sh, u18["2"], dy=7.62)

    r65 = sh.add_sym("Device:R", "R65", "100k", 350, 224, footprint=FP_R0603, mpn="RC0603FR-07100KL", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire_pts([u18["6"], (u18["6"][0], 212), (350, 212), r65["1"]])
    wire_to_gnd(sh, r65["2"])
    sh.wire(350, 212, 372, 212)
    sh.junc(350, 212)
    wire_to_hlabel(sh, "CHB_SHDN", (372, 212), side="right", shape="input", dx=10.16)

    r66 = sh.add_sym("Device:R", "R66", "33R", 364, u18["5"][1], angle=90, footprint=FP_R0603, mpn="RC0603FR-0733RL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(u18["5"][0], u18["5"][1], r66["1"][0], r66["1"][1])
    sh.wire(r66["2"][0], u18["5"][1], 378, u18["5"][1])
    add_tp(sh, "TP10", "TP_CHB_BIT", (374, u18["5"][1]), dy=-10.16)
    sh.junc(374, u18["5"][1])
    wire_to_hlabel(sh, "CHB_BIT", (378, u18["5"][1]), side="right", shape="output", dx=10.16)

    sh.text("CHANNEL B SUMMARY:\n- Optical barrel: SFH 4550 (850nm LED @ 10mA) -> SFH 213 PIN PD (I_ph = 600 uA)\n- TIA: OPA356, Rf = 3.01k, Cf = 2.2pF -> Shot noise +10.9 dB above total amp noise (0-5 MHz)\n- Post-TIA: 2x OPA356 (G = 1113x, BW ≈ 3.9 MHz) -> ~115 mVrms into TLV3501\n- Linearity test (§8.1): sweep RV2, verify V_rms^2 scales linearly with (V_TP8 - 0.60V)/3.01k.", 24, 258, size=1.12)

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print(f"Generated {sh.filename}")

if __name__ == "__main__":
    build_channel_b()
