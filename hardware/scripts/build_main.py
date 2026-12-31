#!/usr/bin/env python3
"""Build the REG r2 main-board hierarchical schematic (schematic only)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicad_gen import Sheet, snap
import re
from sheets_common import *
import sheets_common
from sheet_power_in import build_power_in
from sheet_power_rails import build_power_rails
from sheet_usb_iso import build_usb_iso
from sheet_mcu_r2 import build_mcu
from sheet_sensors_r2 import build_sensors
from sheet_modules_main import build_modules_main

PROJECT = "main"
RAILS_UUID = "10000000-0000-4000-8000-000000000008"
MODS_UUID = "20000000-0000-4000-8000-000000000009"


def build_root():
    sh = Sheet("main.kicad_sch", "REG r2 Main - Root Hierarchical Sheet",
               UUIDS["root"], UUIDS["root"], page_num=1, project_name=PROJECT,
               custom_lib_paths=CUSTOM_LIBS, is_root=True)
    sh.text("RANDOM EVENT GENERATOR (REG) UNIT - REVISION r2 MAIN BOARD (SCHEMATIC ONLY)", 25, 22, size=2.54, bold=True)
    sh.text("Single Makita 18V LXT Input | RP2040 | Isolated USB | Two Standardized Module Slots (mod-cha / mod-chb, interchangeable)", 25, 28, size=1.524)

    pwr = sh.add_sheet_box("Single Makita LXT 18V Input", "power_in.kicad_sch", UUIDS["power"], 2,
        30, 45, 85, 50, [("PACK_ADC", "output", "right", 25.40)])
    rails = sh.add_sheet_box("Main Switch, 5V Buck, 3V3, Chassis", "power_rails.kicad_sch", RAILS_UUID, 3,
        160, 45, 88, 50, [("CHASSIS_GND", "passive", "right", 25.40)])
    usb = sh.add_sheet_box("Galvanic USB Isolation (ADuM3160)", "usb_iso.kicad_sch", UUIDS["usb_iso"], 4,
        295, 45, 88, 50, [("CHASSIS_GND", "passive", "left", 25.40),
                          ("USB_DP", "bidirectional", "left", 12.70),
                          ("USB_DM", "bidirectional", "left", 38.10)])
    left_pins = [("RNG_A", "input", "left", 12.70), ("RNG_B", "input", "left", 22.86),
                 ("CH_EN_A", "output", "left", 33.02), ("CH_EN_B", "output", "left", 43.18),
                 ("PACK_ADC", "input", "left", 60.96)]
    right_pins = [("USB_DP", "bidirectional", "right", 12.70), ("USB_DM", "bidirectional", "right", 22.86),
                  ("I2C0_SDA", "bidirectional", "right", 40.64), ("I2C0_SCL", "bidirectional", "right", 50.80),
                  ("I2C1_SDA", "bidirectional", "right", 60.96), ("I2C1_SCL", "bidirectional", "right", 71.12)]
    mcu = sh.add_sheet_box("RP2040 MCU, Flash & Debug", "mcu.kicad_sch", UUIDS["mcu"], 5,
        160, 120, 88, 105, left_pins + right_pins)
    mods = sh.add_sheet_box("Module Slots A and B (BHR-12-VUA)", "modules.kicad_sch", MODS_UUID, 6,
        30, 120, 85, 105,
        [("RNG_A", "output", "right", 12.70), ("RNG_B", "output", "right", 22.86),
         ("CH_EN_A", "input", "right", 33.02), ("CH_EN_B", "input", "right", 43.18),
         ("I2C0_SDA", "bidirectional", "right", 55.88), ("I2C0_SCL", "bidirectional", "right", 66.04),
         ("I2C1_SDA", "bidirectional", "right", 76.20), ("I2C1_SCL", "bidirectional", "right", 86.36)])
    sns = sh.add_sheet_box("Sensors (optional LIS3MDL on I2C0)", "sensors.kicad_sch", UUIDS["sensors"], 7,
        295, 120, 88, 105,
        [("I2C0_SDA", "bidirectional", "left", 40.64), ("I2C0_SCL", "bidirectional", "left", 50.80)])

    def connect(p1, p2):
        sh.wire(p1[0], p1[1], p2[0], p2[1])

    for s in ["RNG_A", "RNG_B", "CH_EN_A", "CH_EN_B"]:
        connect(mods[s], mcu[s])
    for s in ["I2C0_SDA", "I2C0_SCL"]:
        connect(mcu[s], sns[s])
        # I2C0 also goes to slot A on the module sheet, joined by a matching root label.
        sh.label(s, snap((mcu[s][0] + sns[s][0]) / 2 - 7.62), mcu[s][1], justify="left")
    for s in ["I2C1_SDA", "I2C1_SCL"]:
        wire_to_label(sh, s, mcu[s], side="right", dx=10.16)
    for s in ["USB_DP", "USB_DM"]:
        wire_to_label(sh, s, mcu[s], side="right", dx=10.16)
        wire_to_label(sh, s, usb[s], side="left", dx=10.16)
    for s in ["I2C0_SDA", "I2C0_SCL", "I2C1_SDA", "I2C1_SCL"]:
        wire_to_label(sh, s, mods[s], side="right", dx=10.16)
    # PACK_ADC and CHASSIS_GND by name
    for sig, box, side in [("PACK_ADC", pwr, "right"), ("PACK_ADC", mcu, "left"),
                           ("CHASSIS_GND", rails, "right"), ("CHASSIS_GND", usb, "left")]:
        wire_to_label(sh, sig, box[sig], side=side, dx=10.16)

    sh.rect(30, 235, 383, 278, color=(60, 60, 60, 1))
    sh.text(
        "MAIN BOARD ARCHITECTURE (r2):\n"
        "- Global rails: PACK_FUSED (after F1), +VSW (after SW3 and R85), +5V, +3V3, GND. +VSW is connector pin 1 (VPACK) of both slots.\n"
        "- Channel circuitry lives on plug-in modules: mod-cha (avalanche) and mod-chb (photodiode). Each module makes its own 2.8 V rails.\n"
        "- Slot A I2C = I2C0 (GPIO4/5); slot B I2C = I2C1 (GPIO6/7); GPIO10/11 spare. Temperature is read only from the module TMP118s. Modules are identified by their ADS1115 AIN3 strap and TMP118 serial.\n"
        "- RNG_OUT A/B -> GPIO2/GPIO3 (PIO). CH_EN A/B <- GPIO8/GPIO9, active high.\n"
        "- Chassis star point R11/R10/C9 is the only circuit-GND to chassis bond. Module standoffs are nylon.",
        34, 240, size=1.18)
    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print("Generated", sh.filename)


def set_project(path):
    import glob
    for fn in glob.glob(os.path.join(path, "*.kicad_sch")):
        s = open(fn).read()
        s = s.replace('(project "reg-v1"', '(project "%s"' % PROJECT)
        a = s.index("(title_block")
        b = s.index("(lib_symbols", a)
        tb = s[a:b]
        title = re.search(r'\(title "(.*)"\)', tb).group(1)
        title = re.sub(r"^REG (v1b|v1|r2)( Main Board| Main)?\s*[—-]\s*", "", title)
        title = title.replace("r1b", "r2")
        short = {
            "modules.kicad_sch": "Module Slots A and B",
            "mcu.kicad_sch": "RP2040 MCU, Flash and Debug",
            "sensors.kicad_sch": "Optional Magnetometer",
            "usb_iso.kicad_sch": "Galvanic USB Isolation",
            "power_rails.kicad_sch": "Main Switch, Power Rails, Chassis",
        }
        title = short.get(os.path.basename(fn), title)
        lines = [
            "(title_block",
            '\t\t(title "REG v2 main — ' + title + '")',
            '\t\t(date "2026-12-30")',
            '\t\t(rev "r2")',
            '\t\t(company "PEAR Replication REG v2 — Open Hardware")',
            '\t\t(comment 1 "Main board + two plug-in channel modules | Single Makita 18V LXT")',
            '\t\t(comment 2 "Schematic only | Interface: module-interface.md")',
            "\t)",
            "",
        ]
        s = s[:a] + "\n".join(lines) + "\t" + s[b:]
        open(fn, "w").write(s)


def main():
    assert os.path.abspath(OUT_DIR) == "/workspace/bohm/kicad/reg-v2/main", OUT_DIR
    build_root()
    build_power_in()
    build_power_rails()
    build_usb_iso()
    build_mcu()
    build_sensors()
    build_modules_main()
    set_project(OUT_DIR)
    print("main board generated in", OUT_DIR)

if __name__ == "__main__":
    main()
