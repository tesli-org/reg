#!/usr/bin/env python3
"""Sheet 4: RP2040 Microcontroller, 2MB QSPI Flash, 12MHz Crystal, SWD Debug, GPIO & ADC Mapping."""

import os
from kicad_gen import Sheet
from sheets_common import *

def build_mcu():
    sh = Sheet("mcu.kicad_sch", "REG r2 Main — RP2040 Microcontroller, Flash, Clock & Debug",
               UUIDS["mcu"], UUIDS["root"], page_num=4, custom_lib_paths=CUSTOM_LIBS)

    # --- U4: RP2040 centered at (215, 145) ---
    u4 = sh.add_sym("MCU_RaspberryPi:RP2040", "U4", "RP2040", 215, 145,
                    footprint="Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm",
                    mpn="SC0914(7)", ref_offset=(0, -52), val_offset=(0, 52))

    # GND (pin 57)
    wire_to_gnd(sh, u4["57"], dy=10.16)

    # TESTEN (pin 19) -> GND
    sh.wire(u4["19"][0], u4["19"][1], u4["19"][0] - 7.62, u4["19"][1])
    wire_to_gnd(sh, (u4["19"][0] - 7.62, u4["19"][1]), dy=5.08)

    # Power pins on top:
    # VREG_VOUT (45) -> DVDD (23/50) = +1V1 core rail + 1uF + 100nF
    sh.wire_pts([u4["45"], (u4["45"][0], 82), (u4["23"][0], 82), u4["23"]])
    sh.label("+1V1_CORE", u4["45"][0] - 12, 82, justify="right")
    sh.wire(u4["45"][0], 82, u4["45"][0] - 15.24, 82)
    sh.junc(u4["45"][0], 82)
    c15 = sh.add_sym("Device:C", "C15", "1uF", u4["45"][0] - 15.24, 90, footprint=FP_C0603, mpn="CL10A105KB8NNNC", ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    sh.wire(u4["45"][0] - 15.24, 82, c15["1"][0], c15["1"][1])
    wire_to_gnd(sh, c15["2"])

    # IOVDD (1), USB_VDD (48), VREG_IN (44) -> +3V3
    sh.wire_pts([u4["1"], (u4["1"][0], 78), (u4["44"][0], 78), u4["44"]])
    sh.wire(u4["48"][0], u4["48"][1], u4["48"][0], 78)
    sh.junc(u4["48"][0], 78)
    wire_to_pwr(sh, "+3V3", (u4["48"][0], 78), dy=-7.62)

    # ADC_AVDD (43) filtered via FB1 (600R@100MHz) + 1uF C16 from +3V3
    fb1 = sh.add_sym("Device:FerriteBead", "FB1", "600R@100M", u4["43"][0] + 15.24, 85, angle=90,
                     footprint=FP_FB0603, mpn="BLM18PG601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([u4["43"], (u4["43"][0], 85), fb1["1"]])
    sh.wire(fb1["2"][0], fb1["2"][1], fb1["2"][0] + 7.62, fb1["2"][1])
    wire_to_pwr(sh, "+3V3", (fb1["2"][0] + 7.62, fb1["2"][1]), dy=-7.62)
    c16 = sh.add_sym("Device:C", "C16", "1uF", u4["43"][0] + 7.62, 93, footprint=FP_C0603, mpn="CL10A105KB8NNNC", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    sh.wire(u4["43"][0] + 7.62, 85, c16["1"][0], c16["1"][1])
    sh.junc(u4["43"][0] + 7.62, 85)
    sh.add_pwr("PWR_FLAG", u4["43"][0] + 7.62, 85 - 5.08)
    sh.wire(u4["43"][0] + 7.62, 85, u4["43"][0] + 7.62, 85 - 5.08)
    wire_to_gnd(sh, c16["2"])

    # RP2040 decoupling bank (top right of MCU)
    sh.text("RP2040 DECOUPLING (+3V3 IOVDD / USB_VDD / VREG_IN)", 270, 35, size=1.4, bold=True)
    for idx, (cref, cval, cx) in enumerate([
        ("C17", "100nF", 275), ("C18", "100nF", 290), ("C19", "100nF", 305),
        ("C20", "100nF", 320), ("C21", "10uF", 335)
    ]):
        add_decoupling_cap(sh, cref, cval, cx, 50, "+3V3",
                           mpn="CL21A106KAYNNNE" if cval == "10uF" else "CL10B104KB8NNNC",
                           fp=FP_C0805 if cval == "10uF" else FP_C0603)

    # --- RUN / Reset (pin 26) ---
    r18 = sh.add_sym("Device:R", "R18", "10k", 168, 95, footprint=FP_R0603, mpn="RC0603FR-0710KL", ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    wire_to_pwr(sh, "+3V3", r18["1"], dy=-3.81)
    sh.wire_pts([u4["26"], (168, u4["26"][1]), r18["2"]])
    sw1 = sh.add_sym("Switch:SW_Push", "SW1", "RESET", 152, u4["26"][1],
                     footprint="Button_Switch_SMD:SW_SPST_TL3342", mpn="TL3342F160QG",
                     ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire(168, u4["26"][1], sw1["2"][0], sw1["2"][1])
    sh.junc(168, u4["26"][1])
    wire_to_gnd(sh, sw1["1"], dy=5.08)

    # --- USB_DP (47) & USB_DM (46) -> Hierarchical labels to usb_iso ---
    wire_to_hlabel(sh, "USB_DP", u4["47"], side="left", shape="bidirectional", dx=35.56)
    wire_to_hlabel(sh, "USB_DM", u4["46"], side="left", shape="bidirectional", dx=35.56)

    # --- U5: W25Q16JVSS 2MB QSPI Flash ---
    sh.rect(35, 108, 155, 175)
    sh.text("QSPI FLASH (2MB) & BOOTSEL", 38, 113, size=1.4, bold=True)
    u5 = sh.add_sym("Memory_Flash:W25Q16JVSS", "U5", "W25Q16JVSS", 112, 138,
                    footprint="Package_SO:SOIC-8_5.23x5.23mm_P1.27mm",
                    mpn="W25Q16JVSSIQ", ref_offset=(0, -16), val_offset=(0, 16))
    wire_to_pwr(sh, "+3V3", u5["8"], dy=-5.08)
    wire_to_gnd(sh, u5["4"], dy=5.08)
    add_decoupling_cap(sh, "C22", "100nF", 136, 138, "+3V3", mpn="CL10B104KB8NNNC")

    # Wire QSPI signals via clean local labels (keeps crossing lines crisp and uncluttered)
    qspi_pairs = [
        ("QSPI_SS",   u4["56"], u5["1"]),
        ("QSPI_SD0",  u4["53"], u5["5"]),
        ("QSPI_SD1",  u4["55"], u5["2"]),
        ("QSPI_SD2",  u4["54"], u5["3"]),
        ("QSPI_SD3",  u4["51"], u5["7"]),
        ("QSPI_SCLK", u4["52"], u5["6"]),
    ]
    for net, p_mcu, p_fl in qspi_pairs:
        wire_to_label(sh, net, p_mcu, side="left", dx=12.7)
        wire_to_label(sh, net, p_fl, side="left", dx=12.7)

    # BOOTSEL button + 1k series resistor + 10k pull-up on QSPI_SS
    r19 = sh.add_sym("Device:R", "R19", "10k", 75, 132, footprint=FP_R0603, mpn="RC0603FR-0710KL", ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    wire_to_pwr(sh, "+3V3", r19["1"], dy=-3.81)
    sh.wire_pts([r19["2"], (75, u5["1"][1]), (u5["1"][0] - 12.7, u5["1"][1])])
    r20 = sh.add_sym("Device:R", "R20", "1k", 75, 148, footprint=FP_R0603, mpn="RC0603FR-071KL", ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    sh.wire(75, u5["1"][1], r20["1"][0], r20["1"][1])
    sh.junc(75, u5["1"][1])
    sw2 = sh.add_sym("Switch:SW_Push", "SW2", "BOOTSEL", 55, 158,
                     footprint="Button_Switch_SMD:SW_SPST_TL3342", mpn="TL3342F160QG",
                     ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([r20["2"], (75, 158), sw2["2"]])
    wire_to_gnd(sh, sw2["1"], dy=5.08)

    # --- 12 MHz Crystal Oscillator Y1 ---
    sh.rect(35, 180, 155, 225)
    sh.text("12.000 MHz CRYSTAL (ABM8-272-T3)", 38, 185, size=1.4, bold=True)
    y1 = sh.add_sym("Device:Crystal_GND24", "Y1", "12MHz", 95, 200,
                    footprint="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
                    mpn="ABM8-272-T3", ref_offset=(0, -8), val_offset=(0, 9))
    wire_to_gnd(sh, y1["2"], dy=-5.08)
    wire_to_gnd(sh, y1["4"], dy=5.08)
    c23 = sh.add_sym("Device:C", "C23", "15pF", 72, 208, footprint=FP_C0603, mpn="CL10C150JB8NNNC", ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    c24 = sh.add_sym("Device:C", "C24", "15pF", 118, 208, footprint=FP_C0603, mpn="CL10C150JB8NNNC", ref_offset=(3.2, -1.5), val_offset=(3.2, 1.5))
    r21 = sh.add_sym("Device:R", "R21", "1k", 136, 200, angle=90, footprint=FP_R0603, mpn="RC0603FR-071KL", ref_offset=(0, -3.5), val_offset=(0, 3.5))
    sh.wire_pts([y1["1"], (72, y1["1"][1]), c23["1"]])
    wire_to_gnd(sh, c23["2"], dy=3.81)
    sh.wire_pts([y1["3"], (118, y1["3"][1]), r21["1"]])
    sh.wire(118, y1["3"][1], c24["1"][0], c24["1"][1])
    sh.junc(118, y1["3"][1])
    wire_to_gnd(sh, c24["2"], dy=3.81)
    wire_to_label(sh, "XIN", (72, y1["1"][1]), side="left", dx=10.16)
    sh.junc(72, y1["1"][1])
    wire_to_label(sh, "XOUT", r21["2"], side="right", dx=7.62)
    wire_to_label(sh, "XIN", u4["20"], side="left", dx=12.7)
    wire_to_label(sh, "XOUT", u4["21"], side="left", dx=12.7)

    # --- J7: 10-pin ARM SWD Debug Header ---
    sh.rect(35, 230, 155, 275)
    sh.text("SWD DEBUG HEADER (CORTEX 10-PIN)", 38, 235, size=1.4, bold=True)
    j7 = sh.add_sym("Connector:Conn_ARM_JTAG_SWD_10", "J7", "SWD_10P", 85, 255,
                    footprint="Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD",
                    mpn="FTR-105-03-G-D", ref_offset=(-14, -14), val_offset=(-14, 14))
    wire_to_pwr(sh, "+3V3", j7["1"], dy=-3.81)
    wire_to_gnd(sh, j7["3"], dy=3.81)
    wire_to_gnd(sh, j7["9"], dy=3.81)
    sh.nc(*j7["6"])
    sh.nc(*j7["7"])
    sh.nc(*j7["8"])
    sh.nc(*j7["10"])
    wire_to_label(sh, "SWCLK", j7["4"], side="right", dx=10.16)
    wire_to_label(sh, "SWDIO", j7["2"], side="right", dx=10.16)
    wire_to_label(sh, "SWCLK", u4["24"], side="left", dx=12.7)
    wire_to_label(sh, "SWDIO", u4["25"], side="left", dx=12.7)

    # --- Right side of RP2040: Assigned GPIOs & ADCs -> Hierarchical Labels ---
    gpio_map = {
        "4":  ("RNG_A",        "input"),        # GPIO2  (PIO0 SM0) slot A RNG_OUT
        "5":  ("RNG_B",        "input"),        # GPIO3  (PIO0 SM1) slot B RNG_OUT
        "6":  ("I2C0_SDA",     "bidirectional"),# GPIO4  I2C0 -> slot A
        "7":  ("I2C0_SCL",     "bidirectional"),# GPIO5
        "8":  ("I2C1_SDA",     "bidirectional"),# GPIO6  I2C1 -> slot B
        "9":  ("I2C1_SCL",     "bidirectional"),# GPIO7
        "11": ("CH_EN_A",      "output"),       # GPIO8
        "12": ("CH_EN_B",      "output"),       # GPIO9
        "38": ("PACK_ADC",     "input"),        # GPIO26_ADC0
    }
    used_pins = set(gpio_map.keys())
    for pnum, (net, shape) in gpio_map.items():
        wire_to_hlabel(sh, net, u4[pnum], side="right", shape=shape, dx=25.4)

    # I2C0 4.7k pull-ups on GPIO4 (SDA) and GPIO5 (SCL)
    r22 = sh.add_sym("Device:R", "R22", "4.7k", 252, 102, footprint=FP_R0603, mpn="RC0603FR-074K7L", ref_offset=(-5.5, -1.5), val_offset=(-5.5, 1.5))
    r23 = sh.add_sym("Device:R", "R23", "4.7k", 260, 102, footprint=FP_R0603, mpn="RC0603FR-074K7L", ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    wire_to_pwr(sh, "+3V3", r22["1"], dy=-3.81)
    wire_to_pwr(sh, "+3V3", r23["1"], dy=-3.81)
    sh.wire(252, r22["2"][1], 252, u4["6"][1])
    sh.junc(252, u4["6"][1])
    sh.wire(260, r23["2"][1], 260, u4["7"][1])
    sh.junc(260, u4["7"][1])

    # Mark all unused GPIOs cleanly with no-connect (prevents ERC pin_not_connected)
    all_right_pins = ["2", "3", "4", "5", "6", "7", "8", "9", "11", "12", "13", "14", "15", "16", "17", "18",
                      "27", "28", "29", "30", "31", "32", "34", "35", "36", "37", "38", "39", "40", "41"]
    for pnum in all_right_pins:
        if pnum not in used_pins:
            sh.nc(*u4[pnum])

    sh.text('RP2040 PIO, I2C & TELEMETRY ASSIGNMENT (r2):\n- GPIO2 (PIO0 SM0): slot A RNG_OUT; 100k pull-down on the modules sheet\n- GPIO3 (PIO0 SM1): slot B RNG_OUT; 100k pull-down on the modules sheet\n- GPIO4/5 (I2C0, 100 kHz): slot A module TMP118 (0x49) + ADS1115 (0x48); optional LIS3MDL (0x1C, DNP)\n- GPIO6/7 (I2C1, 100 kHz): slot B module TMP118 (0x49) + ADS1115 (0x48)\n- GPIO8/9: CH_EN_A / CH_EN_B, active high (module off when low, unplugged or MCU in reset)\n- GPIO10/11 (pins 13/14): SPARE, unconnected\n- GPIO26/ADC0: PACK_ADC. GPIO27/28 (ADC1/2), GPIO12-14 and GPIO29: spare', 275, 225, size=1.25)

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print(f"Generated {sh.filename}")

if __name__ == "__main__":
    build_mcu()
