#!/usr/bin/env python3
"""Estimate REG r2 power at 18 V from the r1b load table. Currents below are in mA."""
hk_each = 0.150 + 0.055  # ADS1115 and TMP118, conservative continuous operation
main_sensor_allowance = 0.200  # retained allowance for main pull-ups and optional DNP LIS3MDL
ch_en = 2 * 3.3 / 100  # two 100 kohm module pulldowns, enabled
rng = 0.5 * 2.8 / 100  # each 100 kohm RNG_OUT pulldown, ~50% duty

loads = [
    ("main", "RP2040", 35.0, "+3V3"),
    ("main", "ADuM3160 unit side", 10.0, "+3V3"),
    ("main", "Main I2C pull-ups and optional LIS3MDL allowance", main_sensor_allowance, "+3V3"),
    ("mod-cha", "Channel A analog", 20.5, "+5V -> +2V8"),
    ("mod-chb", "Channel B LED and analog", 39.8, "+5V -> +2V8"),
    ("mod-cha", "ADS1115 + TMP118", hk_each, "+3V3"),
    ("mod-chb", "ADS1115 + TMP118", hk_each, "+3V3"),
    ("mod-cha", "CH_EN pulldown (3.3 V)", ch_en / 2, "+3V3"),
    ("mod-chb", "CH_EN pulldown (3.3 V)", ch_en / 2, "+3V3"),
    ("mod-cha", "RNG_OUT pulldown on main, driven by module", rng, "+2V8"),
    ("mod-chb", "RNG_OUT pulldown on main, driven by module", rng, "+2V8"),
    ("mod-cha", "R84 bias-enable pulldown", 0.050, "+5V"),
    ("mod-cha", "12 V bias plus regulator quiescent (r1b)", 3.1, "VPACK"),
    ("mod-cha", "Added Zener-node divider R86/R87 at 10 V", 10 / 5.9 / 1000, "VPACK"),
    ("main", "UVLO divider", 18 / 1082.5, "VPACK"),
    ("main", "Pack ADC divider", 18 / 1143, "VPACK"),
]
energy = 6.0 * 18.0 * 0.90

def power(load, eff):
    board, _, i, rail = load
    return i * 18 / 1000 if rail == "VPACK" else i * 5 / 1000 / eff

if __name__ == "__main__":
    print(f"+5V total current: {sum(l[2] for l in loads if l[3] != 'VPACK'):.4f} mA")
    for l in loads:
        print(l)
    for eff in (0.85, 0.65):
        totals = {b: sum(power(l, eff) for l in loads if l[0] == b) for b in ("main", "mod-cha", "mod-chb")}
        subtotal = sum(totals.values())
        # Iteratively include fuse and R85 loss.
        loss = 0.0
        for _ in range(5):
            loss = ((subtotal + loss) / 18) ** 2 * (0.47 + 1.0)
        totals["F1 + R85"] = loss
        total = sum(totals.values())
        print(f"Efficiency {eff:.0%}: " + ", ".join(f"{b}={v*1000:.2f} mW" for b, v in totals.items()))
        print(f"  Total {total:.4f} W, {total/18*1000:.2f} mA at 18 V, {total/15*1000:.2f} mA at 15 V; "
              f"{energy/total:.1f} h = {energy/total/24:.2f} days; 30 days requires {30*24*total/energy:.2f} full packs")
