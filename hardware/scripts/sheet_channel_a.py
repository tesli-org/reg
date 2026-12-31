#!/usr/bin/env python3
"""Sheet 5: Channel A — Avalanche Noise Source (BZX84B10), 12V Ultra-Low-Noise Bias (TPS7A4101+LT3042+3xRC),
2-Stage AC-Coupled OPA356 Amplifier, and TLV3501 Fixed-Threshold Comparator."""

import os
from kicad_gen import Sheet
from sheets_common import *

def build_channel_a():
    sh = Sheet("channel_a.kicad_sch", "REG v1b — Channel A: Avalanche Noise & Comparator",
               UUIDS["channel_a"], UUIDS["root"], page_num=5, custom_lib_paths=CUSTOM_LIBS)

    # Section frames
    sh.rect(18, 18, 140, 122)
    sh.text("1. DEDICATED CH A ANALOG LDO (+2V8_CHA, LP5907-2.8)", 21, 23, size=1.5, bold=True)

    sh.rect(148, 18, 400, 122)
    sh.text("2. 12.0V AVALANCHE BIAS: TPS7A4101 PRE-REG (13.5 V) -> LT3042 LDO -> 3-STAGE RC FILTER -> VBIAS SENSE", 151, 23, size=1.5, bold=True)

    sh.rect(18, 132, 400, 272)
    sh.text("3. AVALANCHE DIODE (BZX84B10) -> 2-STAGE AC-COUPLED AMP (2x OPA356) -> FIXED-THRESHOLD COMPARATOR (TLV3501)", 21, 137, size=1.5, bold=True)

    # === 1. Dedicated Channel A +2V8_CHA LDO ===
    fb2 = sh.add_sym("Device:FerriteBead", "FB2", "600R@100M", 44, 60, angle=90,
                     footprint=FP_FB0603, mpn="BLM18PG601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    wire_to_pwr(sh, "+5V", fb2["1"], dy=-7.62)
    u6 = sh.add_sym("Regulator_Linear:LP5907MFX-2.8", "U6", "LP5907MFX-2.8", 80, 62.54,
                    footprint=FP_SOT23_5, mpn="LP5907MFX-2.8/NOPB", ref_offset=(0, -10), val_offset=(0, 11))
    sh.wire_pts([fb2["2"], (64, fb2["2"][1]), u6["1"]])
    sh.wire_pts([(64, u6["1"][1]), (64, u6["3"][1]), u6["3"]])
    sh.junc(64, u6["1"][1])
    wire_to_gnd(sh, u6["2"], dy=7.62)
    sh.nc(*u6["4"])

    c25 = sh.add_sym("Device:C", "C25", "1uF", 56, 72, footprint=FP_C0603, mpn="CL10A105KB8NNNC", ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    sh.wire(56, fb2["2"][1], c25["1"][0], c25["1"][1])
    sh.junc(56, fb2["2"][1])
    sh.add_pwr("PWR_FLAG", 56, fb2["2"][1] - 5.08)
    sh.wire(56, fb2["2"][1], 56, fb2["2"][1] - 5.08)
    wire_to_gnd(sh, c25["2"])

    c26 = sh.add_sym("Device:C", "C26", "10uF", 104, 72, footprint=FP_C0805, mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(u6["5"][0], u6["5"][1], 122, u6["5"][1])
    sh.wire(104, u6["5"][1], c26["1"][0], c26["1"][1])
    sh.junc(104, u6["5"][1])
    wire_to_gnd(sh, c26["2"])
    sh.label("+2V8_CHA", 114, u6["5"][1])
    sh.text("Dedicated LDO for Ch A only\n6.5 uVrms, 82 dB PSRR.\nLocal star-ground island.", 24, 98, size=1.15)

    # === 2. 12.0V Avalanche Bias Supply: TPS7A4101 pre-regulator -> LT3042 ===
    fb3 = sh.add_sym("Device:FerriteBead", "FB3", "600R@100M", 168, 52, angle=90,
                     footprint=FP_FB0603, mpn="BLM18PG601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    wire_to_pwr(sh, "+VSW", fb3["1"], dy=-7.62)

    u7 = sh.add_sym("Regulator_Linear:TPS7A4101DGN", "U7", "TPS7A4101DGN", 205.74, 62,
                    footprint="Package_SO:MSOP-8-1EP_3x3mm_P0.65mm_EP1.73x1.85mm",
                    mpn="TPS7A4101DGNR", ref_offset=(0, -12), val_offset=(0, 12))
    # IN pin 8 and EN pin 5 on the left
    sh.wire_pts([fb3["2"], (182.88, fb3["2"][1]), (182.88, u7["8"][1]), u7["8"]])
    # U7 follows the buck UVLO: +5V rises only when the MAX17501F is enabled.
    en = u7["5"]
    ex = 190.5
    sh.wire(en[0], en[1], ex, en[1])
    rd = sh.add_sym("Device:R", "R84", "100k", ex, en[1] + 10.16, footprint=FP_R0603,
                    mpn="RC0603FR-07100KL", ref_offset=(-9.5, -1.4), val_offset=(-9.5, 1.4))
    sh.wire(ex, en[1], rd["1"][0], rd["1"][1])
    wire_to_gnd(sh, rd["2"], dy=3.81)
    sh.junc(ex, en[1])
    sh.wire(ex, en[1], ex - 5.08, en[1])
    sh.wire(ex - 5.08, en[1], ex - 5.08, en[1] + 30.48)
    sh.add_pwr("+5V", ex - 5.08, en[1] + 30.48, angle=180)
    wire_to_gnd(sh, u7["4"], dy=6.35)
    for pin in ("3", "6", "7"):
        sh.nc(*u7[pin])

    c27 = sh.add_sym("Device:C", "C27", "2.2uF 50V", 174, 72, footprint=FP_C1206, mpn="CL31B225KBHNNNE",
                     ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(174, fb3["2"][1], c27["1"][0], c27["1"][1])
    sh.junc(174, fb3["2"][1])
    sh.add_pwr("PWR_FLAG", 182.88, fb3["2"][1] - 5.08)
    sh.wire(182.88, fb3["2"][1], 182.88, fb3["2"][1] - 5.08)
    sh.junc(182.88, fb3["2"][1])
    wire_to_gnd(sh, c27["2"])

    # OUT pin 1 up to the pre-regulator output rail at y=44
    sh.wire_pts([u7["1"], (u7["1"][0], 44), (254, 44)])
    sh.label("+13V5_PRE", 226, 44)

    # Feedback: Vout = 1.176 V * (1 + 105k/10.0k) = 13.52 V
    r24 = sh.add_sym("Device:R", "R24", "105k 1%", 234, 58, footprint=FP_R0603, mpn="RC0603FR-07105KL",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    r25 = sh.add_sym("Device:R", "R25", "10.0k 1%", 234, 76, footprint=FP_R0603, mpn="RC0603FR-0710KL",
                     ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(234, 44, r24["1"][0], r24["1"][1])
    sh.junc(234, 44)
    sh.wire(r24["2"][0], r24["2"][1], r25["1"][0], r25["1"][1])
    wire_to_gnd(sh, r25["2"])
    fb_y = (r24["2"][1] + r25["1"][1]) / 2
    sh.wire_pts([u7["2"], (222.25, u7["2"][1]), (222.25, fb_y), (234, fb_y)])
    sh.junc(234, fb_y)

    c28 = sh.add_sym("Device:C", "C28", "4.7uF 25V", 246.38, 58, footprint=FP_C0805, mpn="CL21B475KAFNNNE",
                     ref_offset=(3.5, -1.5), val_offset=(3.5, 1.5))
    sh.wire(246.38, 44, c28["1"][0], c28["1"][1])
    sh.junc(246.38, 44)
    wire_to_gnd(sh, c28["2"])

    # LT3042 Ultra-Low-Noise Post-Regulator (13.5V -> 12.00V)
    u8 = sh.add_sym("Regulator_Linear:LT3042xMSE", "U8", "LT3042EMSE", 276, 62,
                    footprint="Package_SO:MSOP-10-1EP_3x3mm_P0.5mm_EP1.68x1.88mm",
                    mpn="LT3042EMSE#PBF", ref_offset=(0, -13), val_offset=(0, 14))
    sh.wire_pts([(254, 44), (254, u8["1"][1]), u8["1"]])
    sh.wire_pts([(254, u8["1"][1]), (254, u8["3"][1]), u8["3"]])
    sh.junc(254, u8["1"][1])
    wire_to_gnd(sh, u8["8"], dy=7.62)
    wire_to_gnd(sh, u8["5"], dy=10.16)
    sh.nc(*u8["4"])
    sh.wire(u8["6"][0], u8["6"][1], u8["6"][0] + 5.08, u8["6"][1])
    wire_to_gnd(sh, (u8["6"][0] + 5.08, u8["6"][1]), dy=10.16)

    r26 = sh.add_sym("Device:R", "R26", "120k 0.1%", 256, 86, footprint=FP_R0603, mpn="ERA-3AEB124V", ref_offset=(-8.0, -1.5), val_offset=(-8.0, 1.5))
    c29 = sh.add_sym("Device:C", "C29", "4.7uF 25V", 264, 86, footprint=FP_C0805, mpn="CL21B475KAFNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire_pts([u8["7"], (256, u8["7"][1]), r26["1"]])
    sh.wire(264, u8["7"][1], c29["1"][0], c29["1"][1])
    sh.junc(264, u8["7"][1])
    wire_to_gnd(sh, r26["2"])
    wire_to_gnd(sh, c29["2"])

    out12_y = u8["10"][1]
    sh.wire(u8["10"][0], out12_y, 304, out12_y)
    sh.wire_pts([u8["9"], (294, u8["9"][1]), (294, out12_y)])
    sh.junc(294, out12_y)


    c30 = sh.add_sym("Device:C", "C30", "4.7uF 25V", 300, out12_y + 12.7, footprint=FP_C0805, mpn="CL21B475KAFNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(300, out12_y, c30["1"][0], c30["1"][1])
    sh.junc(300, out12_y)
    wire_to_gnd(sh, c30["2"])

    rc_x = 312
    prev_x = 304
    for rref, cref in [("R27", "C31"), ("R28", "C32"), ("R29", "C33")]:
        rp = sh.add_sym("Device:R", rref, "1k", rc_x, out12_y, angle=90, footprint=FP_R0603, mpn="RC0603FR-071KL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
        sh.wire(prev_x, out12_y, rp["1"][0], rp["1"][1])
        node_x = rp["2"][0] + 5.08
        sh.wire(rp["2"][0], out12_y, node_x, out12_y)
        cp = sh.add_sym("Device:C", cref, "10uF 25V", node_x, out12_y + 12.7, footprint=FP_C0805, mpn="CL21A106KAFNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
        sh.wire(node_x, out12_y, cp["1"][0], cp["1"][1])
        sh.junc(node_x, out12_y)
        wire_to_gnd(sh, cp["2"])
        prev_x = node_x
        rc_x = node_x + 10.16

    sh.wire(prev_x, out12_y, 376, out12_y)
    sh.label("VBIAS_12V", 360, out12_y)
    add_tp(sh, "TP3", "TP_VBIAS", (366, out12_y), dy=-7.62)
    sh.junc(366, out12_y)

    r30 = sh.add_sym("Device:R", "R30", "100k 0.1%", 376, out12_y + 10.16, footprint=FP_R0603, mpn="ERA-3AEB104V", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    r31 = sh.add_sym("Device:R", "R31", "20k 0.1%", 376, out12_y + 27.94, footprint=FP_R0603, mpn="ERA-3AEB203V", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(376, out12_y, r30["1"][0], r30["1"][1])
    sh.wire(r30["2"][0], r30["2"][1], r31["1"][0], r31["1"][1])
    wire_to_gnd(sh, r31["2"])
    vb_mid = (r30["2"][1] + r31["1"][1]) / 2
    sh.wire(376, vb_mid, 392, vb_mid)
    sh.junc(376, vb_mid)
    c34 = sh.add_sym("Device:C", "C34", "100nF", 386, vb_mid + 10.16, footprint=FP_C0603, mpn="CL10B104KB8NNNC", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(386, vb_mid, c34["1"][0], c34["1"][1])
    sh.junc(386, vb_mid)
    wire_to_gnd(sh, c34["2"])
    wire_to_hlabel(sh, "ADC_VBIAS", (392, vb_mid), side="right", shape="output", dx=7.62)

    # === 3. Avalanche Core + 2-Stage AC-Coupled Amp + Comparator ===
    # Mid-rail bias VREF_CHA = 1.40V
    r32 = sh.add_sym("Device:R", "R32", "10k 0.1%", 34, 224, footprint=FP_R0603, mpn="ERA-3AEB103V", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    r33 = sh.add_sym("Device:R", "R33", "10k 0.1%", 34, 242, footprint=FP_R0603, mpn="ERA-3AEB103V", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(34, r32["1"][1] - 5.08, 34, r32["1"][1])
    sh.label("+2V8_CHA", 34, r32["1"][1] - 5.08, justify="right")
    sh.wire(r32["2"][0], r32["2"][1], r33["1"][0], r33["1"][1])
    wire_to_gnd(sh, r33["2"])
    vref_y = (r32["2"][1] + r33["1"][1]) / 2
    sh.wire(34, vref_y, 56, vref_y)
    sh.junc(34, vref_y)
    c35 = sh.add_sym("Device:C", "C35", "10uF", 50, vref_y + 10.16, footprint=FP_C0805, mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(50, vref_y, c35["1"][0], c35["1"][1])
    sh.junc(50, vref_y)
    wire_to_gnd(sh, c35["2"])
    sh.label("VREF_CHA", 56, vref_y)

    # Avalanche Diode D3 (BZX84B10, 10V +-2% avalanche Zener) biased via R34 (10k -> 200uA)
    r34 = sh.add_sym("Device:R", "R34", "10k 1%", 44, 162, footprint=FP_R0603, mpn="RC0603FR-0710KL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(44, r34["1"][1] - 5.08, 44, r34["1"][1])
    sh.label("VBIAS_12V", 44, r34["1"][1] - 5.08, justify="right")

    d3 = sh.add_sym("Device:D_Zener", "D3", "BZX84B10", 44, 184, angle=270,
                    footprint=FP_SOT23, mpn="BZX84B10LT1G", ref_offset=(4.5, -2.0), val_offset=(4.5, 2.0))
    sh.wire(r34["2"][0], r34["2"][1], d3["1"][0], d3["1"][1])  # K on top
    wire_to_gnd(sh, d3["2"], dy=5.08)                          # A on bottom

    sig_y = 174
    sh.junc(44, sig_y)
    add_tp(sh, "TP4", "TP_CHA_RAW", (54, sig_y), dy=-10.16)
    sh.wire(44, sig_y, 64, sig_y)
    sh.junc(54, sig_y)

    # --- Stage 1: AC-Coupled Non-Inverting Gain G1 = 1 + 10k/680 = 15.7x (OPA356) ---
    c36 = sh.add_sym("Device:C", "C36", "1uF", 68, sig_y, angle=90, footprint=FP_C0603, mpn="CL10B105KP8NNNC", ref_offset=(0, -3.8), val_offset=(0, 3.8))
    sh.wire(64, sig_y, c36["1"][0], c36["1"][1])
    sh.wire(c36["2"][0], sig_y, 92, sig_y)

    r35 = sh.add_sym("Device:R", "R35", "100k", 84, sig_y + 12.7, footprint=FP_R0603, mpn="RC0603FR-07100KL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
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

    # Decoupling C37 for U9
    c37 = sh.add_sym("Device:C", "C37", "100nF", 104, 154, footprint=FP_C0603, mpn="CL10B104KB8NNNC", ref_offset=(-6.0, -1.5), val_offset=(-6.0, 1.5))
    sh.wire(104, c37["1"][1] - 3.81, 104, c37["1"][1])
    sh.label("+2V8_CHA", 104, c37["1"][1] - 3.81, justify="right")
    wire_to_gnd(sh, c37["2"], dy=3.81)

    # Feedback network for U9: R36 (10k) || C38 (2.2pF) from out to (-); R37 (680R) + C39 (1uF) to VREF_CHA
    r36 = sh.add_sym("Device:R", "R36", "10k 1%", 118, 206, angle=90, footprint=FP_R0603, mpn="RC0603FR-0710KL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    c38 = sh.add_sym("Device:C", "C38", "2.2pF", 118, 218, angle=90, footprint=FP_C0603, mpn="CL10C2R2CB8NNNC", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([u9["4"], (104, u9["4"][1]), (104, 218), c38["1"]])
    sh.wire(104, 206, r36["1"][0], r36["1"][1])
    sh.junc(104, 206)
    sh.wire_pts([u9["1"], (136, u9["1"][1]), (136, 218), c38["2"]])
    sh.wire(136, 206, r36["2"][0], r36["2"][1])
    sh.junc(136, 206)

    r37 = sh.add_sym("Device:R", "R37", "680R 1%", 104, 232, footprint=FP_R0603, mpn="RC0603FR-07680RL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    c39 = sh.add_sym("Device:C", "C39", "1uF", 104, 248, footprint=FP_C0603, mpn="CL10B105KP8NNNC", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(104, 218, r37["1"][0], r37["1"][1])
    sh.junc(104, 218)
    sh.wire(r37["2"][0], r37["2"][1], c39["1"][0], c39["1"][1])
    sh.wire(104, c39["2"][1], 104, c39["2"][1] + 5.08)
    sh.label("VREF_CHA", 104, c39["2"][1] + 5.08, justify="right")

    # --- Stage 2: AC-Coupled Non-Inverting Gain G2 = 15.7x (OPA356) -> Total G = 247x (+47.8 dB) ---
    s2_y = u9["1"][1]
    c40 = sh.add_sym("Device:C", "C40", "1uF", 156, s2_y, angle=90, footprint=FP_C0603, mpn="CL10B105KP8NNNC", ref_offset=(0, -3.8), val_offset=(0, 3.8))
    sh.wire(136, s2_y, c40["1"][0], c40["1"][1])
    sh.junc(136, s2_y)
    sh.wire(c40["2"][0], s2_y, 182, s2_y)

    r38 = sh.add_sym("Device:R", "R38", "100k", 174, s2_y + 12.7, footprint=FP_R0603, mpn="RC0603FR-07100KL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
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

    c41 = sh.add_sym("Device:C", "C41", "100nF", 194, 154, footprint=FP_C0603, mpn="CL10B104KB8NNNC", ref_offset=(-6.0, -1.5), val_offset=(-6.0, 1.5))
    sh.wire(194, c41["1"][1] - 3.81, 194, c41["1"][1])
    sh.label("+2V8_CHA", 194, c41["1"][1] - 3.81, justify="right")
    wire_to_gnd(sh, c41["2"], dy=3.81)

    r39 = sh.add_sym("Device:R", "R39", "10k 1%", 208, 208, angle=90, footprint=FP_R0603, mpn="RC0603FR-0710KL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    c42 = sh.add_sym("Device:C", "C42", "2.7pF", 208, 220, angle=90, footprint=FP_C0603, mpn="CL10C2R7CB8NNNC", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([u10["4"], (194, u10["4"][1]), (194, 220), c42["1"]])
    sh.wire(194, 208, r39["1"][0], r39["1"][1])
    sh.junc(194, 208)
    sh.wire_pts([u10["1"], (228, u10["1"][1]), (228, 220), c42["2"]])
    sh.wire(228, 208, r39["2"][0], r39["2"][1])
    sh.junc(228, 208)

    r40 = sh.add_sym("Device:R", "R40", "680R 1%", 194, 234, footprint=FP_R0603, mpn="RC0603FR-07680RL", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    c43 = sh.add_sym("Device:C", "C43", "1uF", 194, 250, footprint=FP_C0603, mpn="CL10B105KP8NNNC", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(194, 220, r40["1"][0], r40["1"][1])
    sh.junc(194, 220)
    sh.wire(r40["2"][0], r40["2"][1], c43["1"][0], c43["1"][1])
    sh.wire(194, c43["2"][1], 194, c43["2"][1] + 5.08)
    sh.label("VREF_CHA", 194, c43["2"][1] + 5.08, justify="right")

    # Spectrum analyzer / oscilloscope test point before comparator
    comp_y = u10["1"][1]
    sh.wire(228, comp_y, 310, comp_y)
    sh.junc(228, comp_y)
    add_tp(sh, "TP5", "TP_CHA_OUT", (250, comp_y), dy=-12.7)
    sh.junc(250, comp_y)

    # --- Fixed-Threshold Comparator U11 (TLV3501AIDBV) + 12-turn Bourns Trimmer RV1 ---
    # Bounded trim network: R41 (47k) -> RV1 (10k 12-turn) -> R42 (47k) => 1.40V +- 140mV
    r41 = sh.add_sym("Device:R", "R41", "47k 0.1%", 270, 200, footprint=FP_R0603, mpn="ERA-3AEB473V", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    rv1 = sh.add_sym("Device:R_Potentiometer", "RV1", "10k 12-TURN", 270, 218, footprint=FP_POT, mpn="3224W-1-103E", ref_offset=(-10.0, -1.5), val_offset=(-10.0, 1.5))
    r42 = sh.add_sym("Device:R", "R42", "47k 0.1%", 270, 236, footprint=FP_R0603, mpn="ERA-3AEB473V", ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire(270, r41["1"][1] - 5.08, 270, r41["1"][1])
    sh.label("+2V8_CHA", 270, r41["1"][1] - 5.08, justify="right")
    sh.wire(r41["2"][0], r41["2"][1], rv1["1"][0], rv1["1"][1])
    sh.wire(rv1["3"][0], rv1["3"][1], r42["1"][0], r42["1"][1])
    wire_to_gnd(sh, r42["2"])

    c44 = sh.add_sym("Device:C", "C44", "100nF", 290, 228, footprint=FP_C0603, mpn="CL10B104KB8NNNC", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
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

    c45 = sh.add_sym("Device:C", "C45", "100nF", 346, 154, footprint=FP_C0603, mpn="CL10B104KB8NNNC", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(346, c45["1"][1] - 3.81, 346, c45["1"][1])
    sh.label("+2V8_CHA", 346, c45["1"][1] - 3.81)
    wire_to_gnd(sh, c45["2"], dy=3.81)

    # SHDN pin (6): CHA_SHDN from RP2040 with 100k pulldown (enabled by default)
    r43 = sh.add_sym("Device:R", "R43", "100k", 336, 224, footprint=FP_R0603, mpn="RC0603FR-07100KL", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire_pts([u11["6"], (u11["6"][0], 212), (336, 212), r43["1"]])
    wire_to_gnd(sh, r43["2"])
    sh.wire(336, 212, 368, 212)
    sh.junc(336, 212)
    wire_to_hlabel(sh, "CHA_SHDN", (368, 212), side="right", shape="input", dx=10.16)

    # Output through 33R series damping resistor R44 -> CHA_BIT + TP6
    r44 = sh.add_sym("Device:R", "R44", "33R", 354, u11["5"][1], angle=90, footprint=FP_R0603, mpn="RC0603FR-0733RL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(u11["5"][0], u11["5"][1], r44["1"][0], r44["1"][1])
    sh.wire(r44["2"][0], u11["5"][1], 372, u11["5"][1])
    add_tp(sh, "TP6", "TP_CHA_BIT", (366, u11["5"][1]), dy=-10.16)
    sh.junc(366, u11["5"][1])
    wire_to_hlabel(sh, "CHA_BIT", (372, u11["5"][1]), side="right", shape="output", dx=10.16)

    sh.text("CHANNEL A SUMMARY:\n- Noise element: BZX84B10 (10V ±2% avalanche Zener @ 200 uA)\n- Amp: 2x OPA356, G_tot = 247x (+47.8 dB), BW ≈ 4.6 MHz, f_HP = 1.6 Hz\n- Comparator: TLV3501 (4.5 ns), fixed 12-turn cermet threshold (no digital lines)\n- Place inside soldered RF shield can on local analog ground island.", 24, 258, size=1.15)

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print(f"Generated {sh.filename}")

if __name__ == "__main__":
    build_channel_a()
