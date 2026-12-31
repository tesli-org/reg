#!/usr/bin/env python3
"""mod-cha local helpers: wraps the shared generator without modifying it.

Adds a shield-can symbol to the mod-cha-local copy of reg-v1.kicad_sym and a
Sheet subclass whose title block says REG v2 Channel A module, rev r2.
"""
import os
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPTS)

from kicad_gen import Sheet  # noqa: E402
import sheets_common  # noqa: E402
from sheets_common import *  # noqa: E402,F401,F403

MOD_DIR = "/workspace/bohm/kicad/reg-v2/mod-cha"
OUT_DIR = os.environ.get("REG_OUT_DIR", MOD_DIR)
if os.path.realpath(OUT_DIR) != os.path.realpath(MOD_DIR):
    raise SystemExit(f"REG_OUT_DIR must be {MOD_DIR}, got {OUT_DIR}")
LOCAL_SYM = os.path.join(OUT_DIR, "reg-v1.kicad_sym")
CUSTOM_LIBS = {"reg-v1": LOCAL_SYM}

FP_R0402 = "Resistor_SMD:R_0402_1005Metric"
FP_C0402 = "Capacitor_SMD:C_0402_1005Metric"
FP_FB0402 = "Inductor_SMD:L_0402_1005Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_C1206 = "Capacitor_SMD:C_1206_3216Metric"
FP_FILM = "Capacitor_THT:C_Rect_L7.3mm_W4.5mm_P5.00mm"

ROOT_UUID = "20000000-0000-4000-8000-0000000000a1"

SHIELD_SYMBOL = '''	(symbol "Shield_Can"
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(property "Reference" "SH" (at 0 6.35 0) (effects (font (size 1.27 1.27))))
		(property "Value" "Shield_Can" (at 0 -6.35 0) (effects (font (size 1.27 1.27))))
		(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(property "Description" "Soldered RF shield can, single ground pin (frame/tabs) tied to module GND" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
		(symbol "Shield_Can_0_1"
			(rectangle (start -6.35 3.81) (end 6.35 -3.81) (stroke (width 0.254) (type dash)) (fill (type background)))
		)
		(symbol "Shield_Can_1_1"
			(pin passive line (at 0 -6.35 90) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
		)
	)
'''


def ensure_shield_symbol():
    with open(LOCAL_SYM, "r", encoding="utf-8") as f:
        text = f.read()
    if '(symbol "Shield_Can"' in text:
        return
    idx = text.rstrip().rfind(")")
    text = text[:idx] + SHIELD_SYMBOL + text[idx:]
    with open(LOCAL_SYM, "w", encoding="utf-8") as f:
        f.write(text)


class ModSheet(Sheet):
    def render(self):
        s = super().render()
        old_start = s.index("	(title_block")
        old_end = s.index("	(lib_symbols")
        tb = (
            "	(title_block\n"
            f"\t\t(title \"{self.title}\")\n"
            "\t\t(date \"2026-12-30\")\n"
            "\t\t(rev \"r2\")\n"
            "\t\t(company \"PEAR Replication REG v2 - Open Hardware\")\n"
            "\t\t(comment 1 \"Avalanche noise (BZX84B10) | BHR-12-VUA interface\")\n"
            "\t\t(comment 2 \"Interface: module-interface.md | Schematic only\")\n"
            "\t)\n"
        )
        return s[:old_start] + tb + s[old_end:]
