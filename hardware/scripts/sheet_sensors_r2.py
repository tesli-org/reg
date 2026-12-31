#!/usr/bin/env python3
"""Sheet 7: Optional Magnetometer (LIS3MDL, DNP)."""

import os
from kicad_gen import Sheet
from sheets_common import *

def build_sensors():
    sh = Sheet("sensors.kicad_sch", "REG r2 Main — Optional Magnetometer (LIS3MDL, DNP)",
               UUIDS["sensors"], UUIDS["root"], page_num=7, custom_lib_paths=CUSTOM_LIBS)

    sh.rect(210, 30, 390, 195)
    sh.text("1. OPTIONAL 3-AXIS MAGNETOMETER (LIS3MDL, I2C 0x1C — DNP)", 214, 36, size=1.6, bold=True)

    # --- U20: LIS3MDL (Optional, DNP) ---
    u20 = sh.add_sym("Sensor_Magnetic:LIS3MDL", "U20", "LIS3MDL (DNP)", 305, 115,
                     footprint="Package_LGA:LGA-12_2x2mm_P0.5mm",
                     mpn="LIS3MDLTR", dnp=True, ref_offset=(0, -17), val_offset=(0, 18))
    wire_to_pwr(sh, "+3V3", u20["5"], dy=-7.62)
    wire_to_pwr(sh, "+3V3", u20["6"], dy=-7.62)
    wire_to_gnd(sh, u20["3"], dy=7.62)
    # ~CS (10) pulled to +3V3 for I2C mode
    r60 = sh.add_sym("Device:R", "R60", "10k (DNP)", 275, 95, footprint=FP_R0603, mpn="RC0603FR-0710KL", dnp=True, ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    wire_to_pwr(sh, "+3V3", r60["1"], dy=-3.81)
    sh.wire_pts([u20["10"], (275, u20["10"][1]), r60["2"]])
    # SDO/SA1 (9) -> 10k pulldown to GND (I2C addr 0x1C)
    r67 = sh.add_sym("Device:R", "R67", "10k (DNP)", 275, 130, footprint=FP_R0603, mpn="RC0603FR-0710KL", dnp=True, ref_offset=(-7.5, -1.5), val_offset=(-7.5, 1.5))
    sh.wire_pts([u20["9"], (275, u20["9"][1]), r67["1"]])
    wire_to_gnd(sh, r67["2"], dy=5.08)
    # C1 (pin 4) -> 100nF to GND
    c62 = sh.add_sym("Device:C", "C62", "100nF (DNP)", 340, 128, footprint=FP_C0603, mpn="CL10B104KB8NNNC", dnp=True, ref_offset=(3.5, -1.5), val_offset=(3.5, 1.5))
    sh.wire_pts([u20["4"], (340, u20["4"][1]), c62["1"]])
    wire_to_gnd(sh, c62["2"])
    sh.nc(*u20["7"])
    sh.nc(*u20["8"])

    # Connect SDA & SCL to local labels matching hierarchical pins
    wire_to_hlabel(sh, "I2C0_SCL", u20["1"], side="left", shape="bidirectional", dx=17.78)
    wire_to_hlabel(sh, "I2C0_SDA", u20["11"], side="left", shape="bidirectional", dx=17.78)

    c63 = sh.add_sym("Device:C", "C63", "100nF (DNP)", 358, 105, footprint=FP_C0603, mpn="CL10B104KB8NNNC", dnp=True, ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    wire_to_pwr(sh, "+3V3", c63["1"], dy=-3.81)
    wire_to_gnd(sh, c63["2"], dy=3.81)

    sh.text("OPTIONAL MAGNETOMETER (Spec §3.4 & §6):\nMarked DNP by default. Populate U20, R60, C62, C63\nif local 3-axis magnetic field logging (mag_xyz)\nis desired. Note: keep non-magnetic enclosure\nhardware (brass/aluminum) near U20.", 220, 155, size=1.25)

    sh.text("TEMPERATURE: the main board has no temperature sensor.\n"
            "Temperatures are read only from the TMP118 on each channel module.", 30, 50, size=1.25)

    with open(os.path.join(OUT_DIR, sh.filename), "w", encoding="utf-8") as f:
        f.write(sh.render())
    print(f"Generated {sh.filename}")

if __name__ == "__main__":
    build_sensors()
