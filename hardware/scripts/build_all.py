#!/usr/bin/env python3
"""Build all 7 sheets of the REG v1 (r1) hierarchical KiCad 9 schematic."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kicad_gen import Sheet
from sheets_common import *
from sheet_power_in import build_power_in
from sheet_power_rails import build_power_rails
from sheet_usb_iso import build_usb_iso
from sheet_mcu import build_mcu
from sheet_channel_a import build_channel_a
from sheet_channel_b import build_channel_b
from sheet_sensors import build_sensors


def build_root():
    sh = Sheet("reg-v1.kicad_sch", "REG v1 — System Architecture (Root Hierarchical Sheet)",
               UUIDS["root"], UUIDS["root"], page_num=1, custom_lib_paths=CUSTOM_LIBS, is_root=True)

    sh.text("RANDOM EVENT GENERATOR (REG) UNIT — REVISION r1b (SCHEMATIC ONLY)", 25, 22, size=2.54, bold=True)
    sh.text("PEAR / GCP Replication Platform | Dual Independent Quantum Noise Channels | Galvanically Isolated USB | Single Makita 18V LXT Input", 25, 28, size=1.524)

    # 6 Hierarchical Sheet Boxes arranged in clean signal-flow layout:
    # Left column: Channel A (top), Channel B (bottom)
    # Center column: Power (top), MCU (middle), Sensors (bottom)
    # Right column: USB Isolation (middle)

    cha = sh.add_sheet_box(
        "Channel A — Avalanche Noise", "channel_a.kicad_sch", UUIDS["channel_a"], 5,
        30, 48, 82, 62,
        [
            ("CHA_BIT",   "output", "right", 15.24),
            ("CHA_SHDN",  "input",  "right", 30.48),
            ("ADC_VBIAS", "output", "right", 45.72),
        ],
    )

    chb = sh.add_sheet_box(
        "Channel B — Photodiode Shot Noise", "channel_b.kicad_sch", UUIDS["channel_b"], 6,
        30, 145, 82, 62,
        [
            ("CHB_BIT",  "output", "right", 15.24),
            ("CHB_SHDN", "input",  "right", 30.48),
            ("ADC_ILED", "output", "right", 45.72),
        ],
    )

    pwr = sh.add_sheet_box(
        "Single Makita LXT 18V Input", "power_in.kicad_sch", UUIDS["power"], 2,
        165, 38, 85, 62,
        [
            ("PACK_ADC",   "output", "right", 33.02),
        ],
    )

    rails = sh.add_sheet_box(
        "Main Switch, 5V Buck, 3V3, Chassis", "power_rails.kicad_sch", "10000000-0000-4000-8000-000000000008", 3,
        305, 38, 88, 42,
        [
            ("CHASSIS_GND", "passive", "left", 20.32),
        ],
    )

    mcu = sh.add_sheet_box(
        "RP2040 MCU, Flash & Debug", "mcu.kicad_sch", UUIDS["mcu"], 4,
        165, 118, 85, 112,
        [
            ("CHA_BIT",   "input",         "left",  10.16),
            ("CHA_SHDN",  "output",        "left",  20.32),
            ("ADC_VBIAS", "input",         "left",  30.48),
            ("CHB_BIT",   "input",         "left",  45.72),
            ("CHB_SHDN",  "output",        "left",  55.88),
            ("ADC_ILED",  "input",         "left",  66.04),
            ("PACK_ADC",   "input",         "left", 101.60),
            ("USB_DP",    "bidirectional", "right", 25.40),
            ("USB_DM",    "bidirectional", "right", 35.56),
            ("I2C0_SDA",  "bidirectional", "right", 76.20),
            ("I2C0_SCL",  "bidirectional", "right", 86.36),
        ],
    )

    usb = sh.add_sheet_box(
        "Galvanic USB Isolation (ADuM3160)", "usb_iso.kicad_sch", UUIDS["usb_iso"], 3,
        305, 118, 88, 62,
        [
            ("CHASSIS_GND", "passive",       "left", 12.70),
            ("USB_DP",      "bidirectional", "left", 25.40),
            ("USB_DM",      "bidirectional", "left", 35.56),
        ],
    )

    sns = sh.add_sheet_box(
        "Sensors (TMP118M & Opt. LIS3MDL)", "sensors.kicad_sch", UUIDS["sensors"], 7,
        305, 195, 88, 42,
        [
            ("I2C0_SDA", "bidirectional", "left", 12.70),
            ("I2C0_SCL", "bidirectional", "left", 22.86),
        ],
    )

    # Wire inter-sheet signals cleanly using orthogonal channels
    def connect(p1, p2, mid_x):
        sh.wire_pts([p1, (mid_x, p1[1]), (mid_x, p2[1]), p2])

    # Ch A -> MCU
    connect(cha["CHA_BIT"],   mcu["CHA_BIT"],   128)
    connect(cha["CHA_SHDN"],  mcu["CHA_SHDN"],  134)
    connect(cha["ADC_VBIAS"], mcu["ADC_VBIAS"], 140)

    # Ch B -> MCU
    connect(chb["CHB_BIT"],  mcu["CHB_BIT"],  128)
    connect(chb["CHB_SHDN"], mcu["CHB_SHDN"], 134)
    connect(chb["ADC_ILED"], mcu["ADC_ILED"], 140)

    # Power -> MCU (route around right of power box down to left of MCU, or clean labels on short stubs)
    # Using matching local labels on short stubs keeps the root diagram super crisp with zero tangled cross-overs!
    for sig in ["PACK_ADC"]:
        wire_to_label(sh, sig, pwr[sig], side="right", dx=12.7)
        wire_to_label(sh, sig, mcu[sig], side="left",  dx=12.7)

    # Power CHASSIS_GND -> USB Isolation CHASSIS_GND
    wire_to_label(sh, "CHASSIS_GND", rails["CHASSIS_GND"], side="left", dx=10.16)
    wire_to_label(sh, "CHASSIS_GND", usb["CHASSIS_GND"], side="left", dx=10.16)

    # MCU -> USB Isolation (direct horizontal!)
    sh.wire(mcu["USB_DP"][0], mcu["USB_DP"][1], usb["USB_DP"][0], usb["USB_DP"][1])
    sh.wire(mcu["USB_DM"][0], mcu["USB_DM"][1], usb["USB_DM"][0], usb["USB_DM"][1])

    # MCU -> Sensors (I2C0)
    connect(mcu["I2C0_SDA"], sns["I2C0_SDA"], 278)
    connect(mcu["I2C0_SCL"], sns["I2C0_SCL"], 284)

    # Architecture & Grounding Notes box at bottom left
    sh.rect(30, 224, 155, 272, color=(60, 60, 60, 1))
    sh.text(
        "SYSTEM ARCHITECTURE NOTES:\n"
        "- Global rails: PACK_FUSED (after F1), +VSW (after SW3 and R85), +5V, +3V3, GND\n"
        "- Ch A & Ch B share NO circuitry beyond +5V feed, GND star-tie, and RP2040.\n"
        "- Separate dedicated LDOs: +2V8_CHA (U6), +2V8_CHB (U12), +2V8_LED (U13).\n"
        "- NO hardware XOR combining; raw streams sampled independently by RP2040 PIO.\n"
        "- 2.5 kVrms USB galvanic isolation (ADuM3160); no isolated DC/DC needed.\n"
        "- Single Makita 18V LXT pack; swap with power off; charging off-board.",
        34, 232, size=1.18
    )

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print(f"Generated {sh.filename}")


def main():
    build_root()
    build_power_in()
    build_power_rails()
    build_usb_iso()
    build_mcu()
    build_channel_a()
    build_channel_b()
    build_sensors()
    print("All 7 sheets generated successfully!")


if __name__ == "__main__":
    main()
