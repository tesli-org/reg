#!/usr/bin/env python3
"""Sheet 3: Galvanic USB Isolation (ADuM3160, 2.5 kVrms Full-Speed 12 Mbps)."""

import os
from kicad_gen import Sheet
from sheets_common import *

def build_usb_iso():
    sh = Sheet("usb_iso.kicad_sch", "REG v1 — Galvanic USB Isolation (ADuM3160)",
               UUIDS["usb_iso"], UUIDS["root"], page_num=3, custom_lib_paths=CUSTOM_LIBS)

    # Host side box (left) & Unit side box (right) separated by isolation barrier
    sh.rect(25, 25, 180, 250, color=(160, 40, 40, 1))
    sh.text("HOST SIDE (ISOLATED — GND_HOST / VBUS_HOST)", 30, 31, size=1.778, bold=True)

    sh.rect(210, 25, 385, 250, color=(0, 100, 140, 1))
    sh.text("UNIT SIDE (BATTERY-POWERED — GND / +3V3)", 215, 31, size=1.778, bold=True)

    # Isolation barrier line
    sh.rect(192, 20, 198, 255, width=0.4, style="dash", color=(200, 0, 0, 1))
    sh.text("2.5 kVrms GALVANIC ISOLATION BARRIER\nNO COPPER POUR / NO SHARED GROUND\nNO ISOLATED DC/DC (ZERO SWITCHING NOISE)", 195, 263, size=1.4, bold=True, justify="center")

    # --- Host USB-C Receptacle J6 ---
    j6 = sh.add_sym("Connector:USB_C_Receptacle_USB2.0_16P", "J6", "USB_C_HOST_ISO", 55, 125,
                    footprint="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
                    mpn="TYPE-C-31-M-12", ref_offset=(0, -28), val_offset=(0, 28))

    # CC1 & CC2 5.1k pulldowns to GND_HOST
    r12 = sh.add_sym("Device:R", "R12", "5.1k", 92, 122, footprint=FP_R0603, mpn="RC0603FR-075K1L", ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    r13 = sh.add_sym("Device:R", "R13", "5.1k", 104, 130, footprint=FP_R0603, mpn="RC0603FR-075K1L", ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    sh.wire_pts([j6["A5"], (92, j6["A5"][1]), r12["1"]])
    sh.wire_pts([j6["B5"], (104, j6["B5"][1]), r13["1"]])
    sh.wire(r12["2"][0], r12["2"][1], r12["2"][0], 170)
    sh.wire(r13["2"][0], r13["2"][1], r13["2"][0], 170)

    # SBU1/SBU2 no-connect
    sh.nc(*j6["A8"])
    sh.nc(*j6["B8"])

    # Shield -> CHASSIS_GND
    sh.wire(j6["S1"][0], j6["S1"][1], j6["S1"][0], 195)
    wire_to_hlabel(sh, "CHASSIS_GND", (j6["S1"][0], 195), side="left", shape="passive", dx=7.62)

    # GND_HOST rail
    sh.wire(j6["A1"][0], j6["A1"][1], j6["A1"][0], 170)
    sh.wire(j6["A1"][0], 170, 190, 170)
    sh.junc(92, 170)
    sh.junc(104, 170)
    sh.label("GND_HOST", 72, 170)
    sh.add_pwr("PWR_FLAG", 72, 174)
    sh.wire(72, 170, 72, 174)
    sh.junc(72, 170)

    # --- ADuM3160 Galvanic USB Isolator U3 (straddling barrier at x=195) ---
    u3 = sh.add_sym("Interface_USB:ADUM3160", "U3", "ADuM3160", 195, 118,
                    footprint="Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm",
                    mpn="ADUM3160BRWZ", ref_offset=(0, -20), val_offset=(0, 21))

    # Host VBUS -> VBUS1 (pin 1) + C10 (10uF) + C11 (100nF)
    vbus1_y = 85
    sh.wire_pts([j6["A4"], (85, j6["A4"][1]), (85, vbus1_y), (u3["1"][0], vbus1_y), u3["1"]])
    sh.label("VBUS_HOST", 95, vbus1_y)
    sh.add_pwr("PWR_FLAG", 95, vbus1_y - 3.81)
    sh.wire(95, vbus1_y, 95, vbus1_y - 3.81)
    sh.junc(95, vbus1_y)

    c10 = sh.add_sym("Device:C", "C10", "10uF", 118, 96, footprint=FP_C0805, mpn="CL21A106KAYNNNE", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    c11 = sh.add_sym("Device:C", "C11", "100nF", 132, 96, footprint=FP_C0603, mpn="CL10B104KB8NNNC", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    for cx, cp in [(118, c10), (132, c11)]:
        sh.wire(cx, vbus1_y, cp["1"][0], cp["1"][1])
        sh.junc(cx, vbus1_y)
        sh.wire(cp["2"][0], cp["2"][1], cx, 170)
        sh.junc(cx, 170)

    # VDD1 (pin 3, internal 3.3V LDO output) -> 100nF C12 to GND_HOST + ties to SPU(5) & PDEN(4) for Full-Speed 12Mbps
    sh.wire(u3["3"][0], u3["3"][1], 150, u3["3"][1])
    sh.wire_pts([(150, u3["3"][1]), (150, u3["5"][1]), u3["5"]])
    sh.wire(150, u3["4"][1], u3["4"][0], u3["4"][1])
    sh.junc(150, u3["4"][1])
    c12 = sh.add_sym("Device:C", "C12", "100nF", 150, 145, footprint=FP_C0603, mpn="CL10B104KB8NNNC", ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(150, u3["5"][1], c12["1"][0], c12["1"][1])
    sh.junc(150, u3["5"][1])
    sh.wire(c12["2"][0], c12["2"][1], 150, 170)
    sh.junc(150, 170)
    sh.add_pwr("PWR_FLAG", 158, u3["3"][1] - 3.81)
    sh.wire(158, u3["3"][1], 158, u3["3"][1] - 3.81)
    sh.junc(158, u3["3"][1])

    # GND1 (pins 2, 8) -> GND_HOST
    sh.wire(u3["2"][0], u3["2"][1], u3["2"][0], 170)
    sh.junc(u3["2"][0], 170)
    sh.wire(u3["8"][0], u3["8"][1], u3["8"][0], 170)
    sh.wire(u3["8"][0], 170, 190, 170)

    # Host D+ (A6/B6) and D- (A7/B7) -> 24R series resistors R14, R15 -> UD+(7), UD-(6)
    sh.wire(j6["A6"][0], j6["A6"][1], j6["A6"][0] + 5.08, j6["A6"][1])
    sh.wire(j6["B6"][0], j6["B6"][1], j6["B6"][0] + 5.08, j6["B6"][1])
    sh.wire(j6["A6"][0] + 5.08, j6["A6"][1], j6["A6"][0] + 5.08, j6["B6"][1])

    sh.wire(j6["A7"][0], j6["A7"][1], j6["A7"][0] + 8.89, j6["A7"][1])
    sh.wire(j6["B7"][0], j6["B7"][1], j6["B7"][0] + 8.89, j6["B7"][1])
    sh.wire(j6["A7"][0] + 8.89, j6["A7"][1], j6["A7"][0] + 8.89, j6["B7"][1])

    r14 = sh.add_sym("Device:R", "R14", "24R", 168, u3["7"][1], angle=90, footprint=FP_R0603, mpn="RC0603FR-0724RL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    r15 = sh.add_sym("Device:R", "R15", "24R", 168, u3["6"][1], angle=90, footprint=FP_R0603, mpn="RC0603FR-0724RL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(r14["2"][0], r14["2"][1], u3["7"][0], u3["7"][1])
    sh.wire(r15["2"][0], r15["2"][1], u3["6"][0], u3["6"][1])
    sh.wire_pts([(j6["A6"][0] + 5.08, j6["A6"][1]), (142, j6["A6"][1]), (142, u3["7"][1]), r14["1"]])
    sh.wire_pts([(j6["A7"][0] + 8.89, j6["A7"][1]), (146, j6["A7"][1]), (146, u3["6"][1]), r15["1"]])

    # --- Secondary (Unit) Side of ADuM3160 ---
    # 3.3V operation (datasheet Table 9): VBUS2(16), VDD2(14), PIN(12), SPD(13) all tied to +3V3
    sh.wire_pts([u3["16"], (u3["16"][0], 85), (240, 85)])
    wire_to_pwr(sh, "+3V3", (240, 85), dy=-7.62)
    sh.wire_pts([u3["14"], (240, u3["14"][1]), (240, 85)])
    sh.junc(240, 85)
    sh.wire_pts([u3["12"], (240, u3["12"][1])])
    sh.junc(240, u3["12"][1])
    sh.wire_pts([u3["13"], (240, u3["13"][1]), (240, u3["14"][1])])
    sh.junc(240, u3["14"][1])

    # Decoupling on VDD2/VBUS2
    add_decoupling_cap(sh, "C13", "100nF", 260, 100, "+3V3", mpn="CL10B104KB8NNNC")
    add_decoupling_cap(sh, "C14", "10uF", 275, 100, "+3V3", mpn="CL21A106KAYNNNE", fp=FP_C0805)

    # GND2 (pins 9, 15) -> unit GND
    wire_to_gnd(sh, u3["9"], dy=10.16)
    wire_to_gnd(sh, u3["15"], dy=10.16)

    # Downstream DD+(10), DD-(11) -> 24R series resistors R16, R17 -> USB_DP, USB_DM to RP2040
    r16 = sh.add_sym("Device:R", "R16", "24R", 260, u3["10"][1], angle=90, footprint=FP_R0603, mpn="RC0603FR-0724RL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    r17 = sh.add_sym("Device:R", "R17", "24R", 260, u3["11"][1], angle=90, footprint=FP_R0603, mpn="RC0603FR-0724RL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(u3["10"][0], u3["10"][1], r16["1"][0], r16["1"][1])
    sh.wire(u3["11"][0], u3["11"][1], r17["1"][0], r17["1"][1])

    wire_to_hlabel(sh, "USB_DP", r16["2"], side="right", shape="bidirectional", dx=25.4)
    wire_to_hlabel(sh, "USB_DM", r17["2"], side="right", shape="bidirectional", dx=25.4)

    sh.text("NOTES:\n- Host VBUS powers ONLY ADuM3160 upstream side (VBUS1).\n- Unit battery (+3V3) powers downstream side (VBUS2/VDD2).\n- No isolated DC/DC converter crosses the barrier, eliminating\n  transformer switching spurs from the analog noise floor.\n- Full-Speed 12 Mbps: SPU=VDD1, PDEN=VDD1, SPD=+3V3, PIN=+3V3.", 220, 195, size=1.25)

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print(f"Generated {sh.filename}")

if __name__ == "__main__":
    build_usb_iso()
