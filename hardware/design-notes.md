# REG revision r2 — Design notes

**Project:** Random Event Generator (REG), PEAR / GCP replication platform  
**Revision:** r2, 2026-12-30 — schematic only, no PCB layout  
**Build:** 3 identical units; each unit has three boards.

> **DO NOT BUILD r1, r1a OR r1b.** All three earlier single-board schematics contain the LT3042 SET short to ground and two channel B shorts (the LED current-sense node grounded through R49, and the TIA U15 inputs joined through R54). Check results are in [verify/audit-legacy.json](verify/audit-legacy.json). **r2 supersedes them.** The earlier projects and archives are retained only as reference.

## 1. Architecture

| Project | Function |
|---|---|
| [main](main/main.kicad_sch) | Single Makita 18 V LXT input, fuse, switch and inrush limiting; MAX17501F 5 V buck with hardware undervoltage cutoff; 3.3 V LDO; RP2040, flash and debug; galvanically isolated USB; chassis star point; two module slots. |
| [mod-cha](mod-cha/mod-cha.kicad_sch) | Channel A avalanche noise: BZX84B10 10 V Zener, 13.5 V → 12 V low-noise bias chain, local 2.8 V supply, amplifiers, comparator, temperature sensor and health ADC. |
| [mod-chb](mod-chb/mod-chb.kicad_sch) | Channel B photodiode shot noise: separate 2.8 V supplies for the 10 mA LED driver and the analog chain, photodiode TIA, amplifiers, comparator, light-tight shield, temperature sensor and health ADC. |

The split makes the independence of the two noise channels visible to a reviewer and physically separates them from the buck, RP2040 and USB. Each channel can be characterized, redesigned or shielded on its own. Modules can be moved between the three units or replaced by dummy modules for control experiments. Each module can use its own four-layer stackup. The costs are extra connectors, assembly and grounding care, which the standardized interface addresses.

Power remains a single Makita pack, charged off-board. The unit is not hot-swappable: turn SW3 off before changing the battery or a module. The Makita pack's built-in button and LEDs indicate its charge; the pack must be mounted so these remain accessible.

## 2. What moved from r1b

| r1b circuit | r2 location and changes |
|---|---|
| Pack input J1, F1 1 A time-lag fuse, TVS, SW3, R85 1 Ω, bulk capacitors, MAX17501F, UVLO, pack-voltage divider, 3.3 V LDO | Remain on main. Undervoltage cutoff remains nominally 14.89 V falling and 15.98 V rising. |
| RP2040, flash, isolated USB, chassis connection, optional DNP LIS3MDL | Remain on main. The main TMP118, its decoupling, pull-ups and the proposed third I2C bus were removed. GPIO10/11 are spare. |
| Channel A TPS7A4101 U7, LT3042 U8, LP5907-2.8 U6, Zener, amplifiers and comparator | Moved to mod-cha. The LT3042 SET pin now connects only to R26 (120 kΩ) and C29. R84, the 100 kΩ pulldown on the bias enable, also moved to mod-cha. |
| Channel B LP5907-2.8 supplies, LED driver, photodiode, amplifiers and comparator | Moved to mod-chb, with renumbered reference designators. The two channel B shorts are fixed. |
| Health readings on RP2040 ADC1/ADC2 | Replaced by one ADS1115 on each module. Only logic-level RNG_OUT and I2C health data leave a module. |
| Comparator shutdown, default enabled | CH_EN is active high and pulled down on each module, so comparators are disabled during reset or when unplugged. CH_EN controls the comparators only; the LED driver and regulators remain powered while +5 V is present. |

Reference designators are unique only within each board. Purchasing and assembly should therefore use the board name with the reference.

## 3. Module interface summary

Full definition: [module-interface.md](module-interface.md). All four connectors are keyed 2×6, 2.54 mm box headers (Adam Tech BHR-12-VUA), connected by 12-way IDC ribbon cables of at most 300 mm recommended length.

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Signal | VPACK | GND | +5V | GND | +3V3 | GND | RNG_OUT | GND | CH_EN | SDA | SCL | GND |

- **VPACK** is +VSW, 15–21 V, used only by channel A. mod-chb leaves pin 1 unconnected.
- **RNG_OUT** passes through 33 Ω on the module. The 2.8 V comparator logic meets the RP2040 input thresholds. The main board pulls each RNG_OUT down with 100 kΩ.
- **I2C:** 100 kHz, slot A on I2C0 (GPIO4/5), slot B on I2C1 (GPIO6/7). Main-board pull-ups are 4.7 kΩ. ADS1115 is at 0x48 and TMP118 at 0x49 on both modules.
- **Grounding:** each module's only ground return is through its connector. Its shield connects to module ground. Use nylon standoffs. The main board retains the single chassis-to-ground star point.

Run `python3 scripts/check_connectors.py` to regenerate the connector data and repeat the check. Result: [verify/connector-check.txt](verify/connector-check.txt), **PASS**.

## 4. Power budget and runtime

Starting from the r1b load table, the former 1.5 mA group (main TMP118, pull-ups and optional LIS3MDL) was removed. Each module now has its own ADS1115 and TMP118. The budget uses continuous operation for those devices, which is conservative for 1 Hz logging: ADS1115 150 µA and TMP118 55 µA (TI lists about 1.4 µA average at 1 Hz). A 0.20 mA allowance remains on main for I2C pull-ups and the optional DNP magnetometer.

| Board | Load | Current | Supply |
|---|---|---:|---|
| Main | RP2040 | 35.0 mA | +3V3 |
| Main | ADuM3160, unit side | 10.0 mA | +3V3 |
| Main | I2C pull-ups and optional LIS3MDL allowance | 0.20 mA | +3V3 |
| Main | UVLO and pack-voltage dividers at 18 V | 32.4 µA | Pack |
| mod-cha | Analog through local LP5907-2.8 U6 | 20.5 mA | +5V → +2V8 |
| mod-cha | 12 V bias chain and regulator quiescent currents | 3.1 mA | Pack → 13.5 V → 12 V |
| mod-cha | R84 bias-enable pulldown | 0.050 mA | +5V |
| mod-chb | LED and analog through separate LP5907-2.8 regulators U1 and U2 | 39.8 mA | +5V → +2V8 |
| Each module | ADS1115 + TMP118 | 0.205 mA | +3V3 |
| Each module | CH_EN pulldown, channel enabled | 0.033 mA | +3V3 |
| Each module | Average current into main RNG_OUT pulldown, 50% duty | 0.014 mA | +2V8 |

The three local 2.8 V LDOs moved from r1b to the modules; no additional 2.8 V regulator was added. They still take the main board's +5 V. Their dissipation is included because the budget counts the full current at the 5 V input: (5 − 2.8) V × 20.5 mA = **45.1 mW** on mod-cha and (5 − 2.8) V × 39.8 mA = **87.6 mW** on mod-chb. The module housekeeping circuits share the main board's LP5907-3.3, which also passes its load current from +5 V. Total +5 V load is **106.05 mA (0.530 W)**. The added R86/R87 sense divider draws about 1.7 µA and is included.

Pack power below applies the r1b forced-PWM buck efficiency range and includes the estimated loss in F1 and R85 (0.47 Ω + 1 Ω), distributed separately. Calculation: [scripts/power_budget.py](scripts/power_budget.py), output [verify/power-budget.txt](verify/power-budget.txt).

| Board | Pack power at 85% buck efficiency | Pack power at 65% buck efficiency |
|---|---:|---:|
| Main | 266.5 mW | 348.3 mW |
| mod-cha | 178.2 mW | 215.9 mW |
| mod-chb | 235.6 mW | 308.1 mW |
| F1 + R85 | 2.1 mW | 3.5 mW |
| **Total** | **0.682 W** | **0.876 W** |
| Current at 18 V | 37.9 mA | 48.7 mA |
| **One BL1860B, 6 Ah** | **142.4 h (5.94 days)** | **111.0 h (4.62 days)** |

Usable energy of one Makita BL1860B: 6.0 Ah × 18 V × 90% = **97.2 Wh**. One pack lasts approximately **4.6–5.9 days**, essentially the same as r1b, and exceeds the 48 h requirement. The r2 estimate is slightly sensitive to how the old 1.5 mA lump is decomposed; retaining that entire allowance would reduce runtime by only a few minutes. These values are estimates and should be measured.

A 30-day calibration needs about 5.1–6.5 full packs. Plan to change the pack about every 4–5 days. Continue the segmented calibration procedure: stop acquisition, turn SW3 off, replace the pack, close the enclosure, and discard a settling interval after each boot. Split analysis on changes in boot counter, backward uptime or data gaps, and do not compute autocorrelation across segment boundaries.

With UVLO tripped and SW3 still on, the same leakage paths as r1b remain, previously estimated at about 32–52 µA. Turn SW3 off or remove the pack for storage.

## 5. Module-swap experimental controls

- **Serial number:** each module's TMP118 factory 48-bit unique ID. Read it at boot and store it in every packet.
- **Type:** ADS1115 AIN3 is tied to ground on mod-cha and to +3V3 on mod-chb. Below 0.5 V means channel A, above 2.5 V means channel B; intermediate readings are a fault.
- Rotate the channel A and channel B modules among the **three units** in a preplanned schedule, so that unit effects can be separated from channel and module effects. Keep the module type matched to its slot for normal runs; firmware flags a mismatch.
- Power the unit off before every module swap. Record the unit, slots, old and new serials, time, boot counter and reason in the session log. Use a new segment after each swap.
- For control runs, replace one or both modules with a dummy or deterministic pseudo-random module, or remove a module, and log that configuration. Keep a fixed baseline segment before and after swaps.
- Bench-characterize each module before integration and record its Zener voltage or LED current, comparator duty cycle and autocorrelation against its serial number.

## 6. Packet fields (specification §6)

Proposed fields; the original specification file has not been edited.

    unit_id | gps_time | seq_no | channel | raw_bits[] | masked_bits[] | health_flags | pack_v | boot_counter | uptime_ms | reset_reason | mag_xyz (optional) | fw_hash | prev_hash | block_hash
    | slot_a_type | slot_a_serial | slot_a_temp | slot_a_s0 | slot_a_s1 | slot_a_s2
    | slot_b_type | slot_b_serial | slot_b_temp | slot_b_s0 | slot_b_s1 | slot_b_s2

| Field | Meaning |
|---|---|
| pack_v | Main-board pack voltage: V_ADC × 1143/143. |
| boot_counter, uptime_ms, reset_reason, gps_time | Persistent session counter and timing for splitting runs across power cycles. |
| slot_x_type | Channel A or channel B from AIN3, or none if the slot does not respond. |
| slot_x_serial | Module TMP118 unique ID. |
| slot_x_temp | Module temperature; these are the only logged temperatures. |
| slot_x_s0, s1, s2 — channel A | 12 V bias, Zener cathode DC voltage, local 2.8 V rail. |
| slot_x_s0, s1, s2 — channel B | LED current sense (10 mA ≈ 0.500 V at 49.9 Ω), TIA DC output, local 2.8 V rail. |

These replace r1b's single `temp`, `vbias` and `led_current` fields. Use ADS1115 single-ended conversion, ±4.096 V full-scale range.

- Channel A bias = AIN0 × 6 (R30 100 kΩ / R31 20 kΩ).
- Channel A Zener voltage = AIN1 × (4.7 + 1.2) / 1.2 = **AIN1 × 4.9167**. With R86 4.7 MΩ and R87 **1.2 MΩ**, the divider ratio is **0.203390**: **10 V → 2.034 V** and **12 V → 2.441 V**. Allowing ±1% on both resistors, AIN1 is 2.002–2.066 V at 10 V and 2.402–2.480 V at 12 V.
- Channel B photocurrent = (AIN1 − 0.60 V) / 3.01 kΩ.

As before, it is more efficient to transmit only raw bits over USB and reconstruct masked bits on the host.

## 7. Verification and audit

ERC on all three projects: **0 errors**.

| Project | Errors | Warnings |
|---|---:|---:|
| main | 0 | 84: 82 footprint-library warnings and 2 unconnected wire endpoints |
| mod-cha | 0 | 76 footprint-library warnings |
| mod-chb | 0 | 74 footprint-library warnings |

ERC does not detect every unintended connection, so the wire-through-pin audits are separate.

1. **LT3042 SET:** in r1/r1a/r1b, U8 pin 7 was grounded, which would have removed the 12 V bias. Fixed on mod-cha.
2. **Channel B LED sense:** a ground wire passed through both pins of R49, grounding the LED current-sense node (U14.2, Q1.2 and R50.1). On mod-chb, the corresponding R9 (49.9 Ω) connects U3.2/Q1.2/R10.1 to ground through its other terminal as intended.
3. **Channel B photodiode:** the photodiode wire passed through R54.1 and joined TIA U15's + and − inputs. On mod-chb, U4.4 (−) is on the photodiode cathode and U4.3 (+) is on its separate reference divider.
4. **Current r2 audit:** mod-cha and mod-chb have no wires through pins and no shorted two-terminal parts. Main has one flagged branch on R19.2: two collinear wire segments end on that pin and intentionally connect the QSPI_SS pull-up, QSPI_SS and R20. All are the intended chip-select net, so it was left unchanged. Other reported IC pins on power rails are intended enables, feedback, address and type-strap connections.
5. **R87 substitution:** RC0402FR-071M18L (1.18 MΩ) had zero DigiKey stock, with replenishment expected 26 April 2027. It was replaced by **YAGEO RC0402FR-071M2L**, 1.2 MΩ, 0402, 1%, active, 108,428 in stock on 2026-12-30. The regenerated netlist differs only in R87's value and MPN; see [verify/mod-cha-r87-netlist-diff.txt](verify/mod-cha-r87-netlist-diff.txt). No connectivity was changed during finalization.

Audit reports are saved as `verify/audit-main.*`, `verify/audit-mod-cha.*` and `verify/audit-mod-chb.*`.

## 8. Open and unverified items

- **Connector footprints:** compare `Connector_IDC:IDC-Header_2x06_P2.54mm_Vertical` with the Adam Tech BHR-12-VUA drawing, and check pin 1 and key orientation on the first assembled IDC cable with a continuity test. Most standard footprint libraries are not installed on the machine used for ERC.
- **Shield cans:** the mod-chb MS548-10S footprint is an approximate perimeter pattern and must be checked against the Masach drawing. **mod-cha SH1 has no assigned MPN** and uses a generic footprint; purchasing provisionally includes a second MS548-10S, whose fit over channel A is unverified.
- **Optics:** confirm that the SFH4550 LED, SFH213 photodiode and optical barrel fit horizontally under the 11 mm channel B shield, and verify light tightness. The earlier optical-barrel dimensions may conflict with the can height.
- **Film capacitors:** the eight 1 µF TDK B32529C0105J000 capacitors now use `Capacitor_THT:C_Rect_L7.3mm_W4.5mm_P5.00mm`. Verify body dimensions, lead pitch and height under both shields against the TDK drawing.
- **Remaining purchasing footprint differences:** [purchasing/footprint-mismatches.csv](purchasing/footprint-mismatches.csv). In particular, main **C7/C8** are polarized 47 µF 35 V electrolytics but still use a nonpolarized symbol and a 1210 footprint; positive is +VSW. Main also retains other footprints for the original 0603 parts where 0402 parts were selected, plus USB-C, SWD, inductor and test-point differences.
- **TMP118:** each module uses the user-approved 4-ball 0.3 mm-pitch TMP118MBIYMSR, rated −20 to 85 °C. Confirm PCB fabrication and stencil/reflow assembly. Keep the sensor near the noise source and away from light.
- **Buck behavior:** measure MAX17501F efficiency at this light load, startup, and the 600 kHz spur and its harmonics on both RNG channels. Measure actual UVLO thresholds and shutdown drain.
- **Protection:** F1's 50 A interrupting rating remains marginal for a dead short across a Makita pack. The SMAJ24A clamp (38.9 V) exceeds the 35 V rating of C7/C8. Measure switch-on inrush with the module cables attached. Use a current-limited bench supply for first power-up.
- **Module signals:** check RNG_OUT and I2C waveforms with the final cable lengths. Verify that each absent, disabled or mismatched module is flagged by firmware.
- **Firmware and specification:** implement the new GPIO assignments, inverted default behavior, I2C addresses and packet fields, and update the original specification to match.
- **Carried-over purchasing data:** newly added parts were checked on DigiKey on 2026-12-30. Prices and stock for other carried-over parts come from the r1b purchasing list. The flash W25Q16JVSSIQ is obsolete but was still in stock.
- **Ribbon cable quantity:** DigiKey lists the 1 m Würth ribbon with a lowest displayed quantity of 10. The order includes 10 lengths; confirm whether a smaller quantity can be purchased.

## 9. Purchasing and files

See [purchasing/purchasing-summary.md](purchasing/purchasing-summary.md) for totals. Run `python3 scripts/export_final.py` to regenerate PDFs, BOMs, netlists and ERC reports, followed by `python3 scripts/build_purchasing.py` if purchasing data need refreshing.

**Datasheets:** ADI MAX17501; TI TPS7A4101; Analog Devices LT3042; TI LP5907; TI ADS1115; TI TMP118; TI TLV3501; Raspberry Pi RP2040.
