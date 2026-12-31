#!/usr/bin/env python3
"""Shared UUIDs, paths, and layout helpers for REG v1 hierarchical schematic."""

import os

OUT_DIR = os.environ.get("REG_OUT_DIR", "/workspace/bohm/kicad/reg-v2/_unset_out")
CUSTOM_LIBS = {"reg-v1": os.path.join(OUT_DIR, "reg-v1.kicad_sym")}

# Fixed deterministic UUIDs for hierarchical sheet linking
UUIDS = {
    "root":      "10000000-0000-4000-8000-000000000001",
    "power":     "10000000-0000-4000-8000-000000000002",
    "usb_iso":   "10000000-0000-4000-8000-000000000003",
    "mcu":       "10000000-0000-4000-8000-000000000004",
    "channel_a": "10000000-0000-4000-8000-000000000005",
    "channel_b": "10000000-0000-4000-8000-000000000006",
    "sensors":   "10000000-0000-4000-8000-000000000007",
}

FP_R0603 = "Resistor_SMD:R_0603_1608Metric"
FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_C1206 = "Capacitor_SMD:C_1206_3216Metric"
FP_FB0603 = "Inductor_SMD:L_0603_1608Metric"
FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"
FP_SOT23_5 = "Package_TO_SOT_SMD:SOT-23-5"
FP_SOT23_6 = "Package_TO_SOT_SMD:SOT-23-6"
FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"
FP_POT = "Potentiometer_SMD:Potentiometer_Bourns_3224W_Vertical"

def wire_to_gnd(sh, pt, dy=5.08):
    x, y = pt
    sh.wire(x, y, x, y + dy)
    sh.add_pwr("GND", x, y + dy)

def wire_to_pwr(sh, pwr_name, pt, dy=-5.08):
    x, y = pt
    sh.wire(x, y, x, y + dy)
    sh.add_pwr(pwr_name, x, y + dy)

def wire_to_hlabel(sh, name, pt, side="right", shape="bidirectional", dx=7.62):
    x, y = pt
    if side == "right":
        sh.wire(x, y, x + dx, y)
        sh.hlabel(name, x + dx, y, shape=shape, angle=0, justify="left")
    else:
        sh.wire(x, y, x - dx, y)
        sh.hlabel(name, x - dx, y, shape=shape, angle=180, justify="right")

def wire_to_label(sh, name, pt, side="right", dx=5.08):
    x, y = pt
    if side == "right":
        sh.wire(x, y, x + dx, y)
        sh.label(name, x + dx, y, angle=0, justify="left")
    else:
        sh.wire(x, y, x - dx, y)
        sh.label(name, x - dx, y, angle=0, justify="right")

def add_decoupling_cap(sh, ref, val, x, y, pwr_name, mpn="", fp=FP_C0603):
    p = sh.add_sym("Device:C", ref, val, x, y, footprint=fp, mpn=mpn, ref_offset=(3.0, -1.5), val_offset=(3.0, 1.5))
    wire_to_pwr(sh, pwr_name, p["1"], dy=-3.81)
    wire_to_gnd(sh, p["2"], dy=3.81)
    return p

def add_tp(sh, ref, val, pt, dy=-5.08):
    x, y = pt
    sh.wire(x, y, x, y + dy)
    sh.add_sym("Connector:TestPoint", ref, val, x, y + dy, footprint=FP_TP, mpn="5015", ref_offset=(0, -3.5), val_offset=(0, -1.5))
