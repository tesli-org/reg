# REG r2 module interface

Status: interface definition for r2. r1b in `/workspace/bohm/kicad/reg-v1/` is unchanged.

r2 splits one REG unit into a **main board** and two plug-in modules, **mod-cha** (avalanche noise) and **mod-chb** (photodiode shot noise). Both modules use the same 12-pin connector and the same pinout. A module may be plugged into either slot; firmware identifies the module type from the module itself (section 6).

## 1. Connector pinout (fixed)

| Pin | Signal | Direction (module view) | Use |
|---:|---|---|---|
| 1 | VPACK | main → module | Pack voltage after F1, SW3 and R85 (+VSW), 15–21 V. Channel A bias chain only. **Channel B leaves pin 1 unconnected.** |
| 2 | GND | — | Ground |
| 3 | +5V | main → module | From the main MAX17501F buck. Feeds the module 2.8 V LDOs. |
| 4 | GND | — | Ground |
| 5 | +3V3 | main → module | Housekeeping only: module TMP118 and I2C ADC. Ferrite bead and local decoupling on each module. |
| 6 | GND | — | Ground, return beside RNG_OUT |
| 7 | RNG_OUT | module → main | Comparator output through a 33 Ω series resistor on the module |
| 8 | GND | — | Ground, return beside RNG_OUT |
| 9 | CH_EN | main → module | RP2040 output. High = channel enabled. See section 4. |
| 10 | SDA | bidirectional | I2C data |
| 11 | SCL | main → module | I2C clock |
| 12 | GND | — | Ground |

Pin numbering is the standard dual-row numbering: odd pins 1, 3, 5, 7, 9, 11 are one row, even pins 2, 4, 6, 8, 10, 12 are the other row. Pin 1 and pin 2 face each other. Pin 7 (RNG_OUT) therefore sits directly opposite pin 8 (GND) and beside pins 5 and 9 in its own row.

The same mapping is used on main slot A, main slot B, mod-cha and mod-chb. A script compares the four connector instances by netlist (see design notes).

## 2. Physical connector and cable

Andrey's preference is followed: 2.54 mm shrouded box header plus IDC ribbon.

| Item | MPN | DigiKey PN | Notes |
|---|---|---|---|
| Board header, 2×6, 2.54 mm, through hole, vertical, 4-wall shroud, polarizing key | Adam Tech **BHR-12-VUA** | **2057-BHR-12-VUA-ND** | 3 A per contact. Checked on the DigiKey product page: active, 4,133 in stock, $0.61 at qty 1. Used on main slot A, main slot B, and both modules (4 per unit). |
| Cable socket, 12 position, IDC, polarizing key | Adam Tech **FCS-12-SG** | **2057-FCS-12-SG-ND** | Same manufacturer and 2.54 mm IDC family. Active, 10,287 in stock, $0.43 at qty 1. Two per cable, four per unit. |
| Ribbon cable, 12 conductor, 1.27 mm pitch, 28 AWG, 1 m | Würth **63911215521CAB** | **732-11802-ND** | 1 A per conductor. Active, 110 in stock. DigiKey lists $2.147 at qty 10; the qty-1 price was not shown in the fetched page. Each purchased unit is one pre-cut 1 m length, enough for both module cables; see purchasing/purchasing-summary.md. |

Why 2.54 mm rather than 2.0 mm or 1.27 mm: the shroud and polarizing key prevent reversed insertion, the contacts are rated 3 A, IDC ribbon is easy to make to any length in the shop, and the larger pitch is more tolerant of repeated module swaps. The 2×6 size is small enough. A 2.0 mm system would save little area and would need a different cable.

KiCad footprint: `Connector_IDC:IDC-Header_2x06_P2.54mm_Vertical` (confirm the shroud outline and pin-1 mark against the Adam Tech drawing before layout). The footprint library is not installed on this machine, so ERC reports the usual footprint-link warnings.

**Current per pin.** Header 3 A, ribbon conductor 1 A. Loads are far below that:

| Pin | Channel A module | Channel B module |
|---|---|---|
| VPACK | about 3.1 mA (12 V bias chain and regulator quiescent) | not connected |
| +5V | about 20.5 mA (analog, from the 2.8 V LDO) | about 39.8 mA (LED plus analog) |
| +3V3 | under 1 mA (TMP118 and ADS1115, plus divider current) | under 1 mA |

Allow at least 10 mA on VPACK, 40 mA on Channel A +5V, 60 mA on Channel B +5V, and 2 mA on each +3V3. Four ground pins share the return, so ground-pin current is under 20 mA each.

**Grounds next to RNG_OUT.** Pins 6 and 8 are ground, and pin 8 is directly opposite pin 7. The comparator edge returns through the adjacent ground conductor instead of through a distant ground, which keeps the loop area small, limits ground bounce, and puts a grounded conductor beside the fast edge to reduce coupling into SDA, SCL and CH_EN.

**Cable length.** The TLV3501 rise and fall times are 1.5 ns. A 1.27 mm ribbon pair propagates at roughly 5 ns/m. With the 33 Ω series resistor at the source, the edge is slowed but the line is not perfectly matched (ribbon impedance is roughly 100 Ω), so reflections occur. Round-trip delay of a 0.30 m cable is about 3 ns, and reflections decay within a few round trips, well under 50 ns. The RNG is sampled at intervals of 1 µs or longer, so the edge is settled long before the sample. **Recommended maximum cable length: 300 mm. Do not exceed 500 mm** without checking the edge at the RP2040 pin. Keep each cable away from the USB cable and the pack leads.

## 3. Electrical specification

| Rail | Range | Notes |
|---|---|---|
| VPACK | 15–21 V | +VSW, after F1, SW3 and R85. UVLO turns the buck off near 15 V. |
| +5V | 5.0 V nominal | MAX17501F. LP5907 input maximum is 5.5 V. |
| +3V3 | 3.3 V nominal | LP5907-3.3 on the main board. Module housekeeping only. |
| Module analog | 2.8 V | Local LP5907-2.8 on each module, fed from +5V. |

**Logic levels.** The TLV3501 is powered from the module 2.8 V rail. Its output swing is specified within 50 mV of each rail at ±1 mA, so a high is at least about 2.75 V and a low is at most about 50 mV. The RP2040 datasheet gives VIH = 2.0 V minimum and VIL = 0.8 V maximum at IOVDD = 3.3 V. A 2.75 V high has about 0.75 V margin, and a 50 mV low has about 0.75 V margin. **No level shifter is required.** The RP2040 input leakage is 1 µA maximum, so the DC drop in the 33 Ω resistor is negligible.

CH_EN is a 3.3 V RP2040 output. On the module it drives the gate of an N-MOSFET, not the comparator shutdown pin directly. See section 4.

**I2C.**
- I2C0: GPIO4 SDA (pin 6), GPIO5 SCL (pin 7) → **slot A**. These are the r1b I2C0 pins.
- I2C1: GPIO6 SDA (pin 8), GPIO7 SCL (pin 9) → **slot B**. GPIO6 and GPIO7 were CHA_SHDN and CHB_SHDN in r1b.
- Pull-ups are on the **main board**, one pair per bus, 4.7 kΩ to +3V3. Modules do not fit bus pull-ups.
- Speed: **100 kHz**. Health data is logged at 1 Hz, so 400 kHz is unnecessary, and 100 kHz is more tolerant of cable capacitance.
- RNG_OUT A: GPIO2 (pin 4). RNG_OUT B: GPIO3 (pin 5). Both can be sampled by PIO.
- CH_EN A: GPIO8 (pin 11). CH_EN B: GPIO9 (pin 12).
- Pack ADC: GPIO26 / ADC0 (pin 38), unchanged.

**Temperature sensing.** The main board has no TMP118 and no PIO I2C bus. Temperature is read only from the **TMP118MBIYMSR on each channel module**, at 0x49, over that slot's I2C bus: I2C0 on GPIO4/5 for slot A and I2C1 on GPIO6/7 for slot B. **GPIO10 (pin 13) and GPIO11 (pin 14)** are spare and unconnected. The optional DNP LIS3MDL magnetometer remains on I2C0 at 0x1C.

## 4. CH_EN default: module off when unplugged or MCU is in reset

TLV3501 shutdown is active high, and the thresholds are referred to its own 2.8 V supply: the comparator is disabled when SHDN is within 0.9 V of V+ (above about 1.9 V) and enabled when SHDN is more than 1.7 V below V+ (below about 1.1 V). The shutdown pin is a signal input, limited to (V+) + 0.3 V, so a 3.3 V logic high must not be applied to it.

Each module therefore has an inverting N-MOSFET stage:

- CH_EN has a **100 kΩ pull-down on the module**.
- CH_EN drives the MOSFET gate through 1 kΩ.
- The MOSFET drain is the comparator SHDN pin, with a **100 kΩ pull-up to the module 2.8 V rail**.

| Condition | CH_EN | SHDN | Comparator |
|---|---|---|---|
| Running, channel enabled | high, 3.3 V | low, near 0 V | enabled |
| Running, channel disabled | low | high, 2.8 V | shut down |
| Module unplugged | pulled low on the module | high | shut down |
| RP2040 in reset or unpowered | GPIO high-Z, pulled low on the module | high | shut down |

A module is therefore **off by default**. In r1b the shutdown pins were pulled down, so a channel was enabled by default. r2 reverses that default, as requested.

In shutdown the TLV3501 output is high impedance. Each RNG_OUT has a 100 kΩ pull-down on the **main board**, so a disabled or absent module reads low rather than floating. Firmware must still treat a disabled channel as invalid.

The Channel A bias regulators are not switched by CH_EN. They follow +5V, as in r1b: the TPS7A4101 enable is tied to connector +5V, with a local 100 kΩ discharge resistor. When the main buck is off, +5V is off and the bias chain is off.

## 5. Module ADC

**Choice: ADS1115IDGSR**, 16-bit, four single-ended inputs, I2C, VSSOP-10. DigiKey 296-38849-1-ND, 19,604 in stock, $7.08 at qty 1.

Why ADS1115 rather than MCP3427/MCP3428:
- Four single-ended inputs are needed: three measurements plus the type-ID strap. MCP3427 has two channels. MCP3428 has four, but in a 14-pin SOIC or TSSOP.
- ADS1115 noise at ±2.048 V is 62.5 µV RMS, equal to 1 LSB, and the part is 16-bit noise-free at that range up to 128 SPS. Health logging is 1 Hz and looks for drift of millivolts, so this resolution is far more than required.
- MCP3428 is quieter (2.5 µV RMS at 15 SPS, 16-bit), which matters for precision measurement but not for 1 Hz health logs.
- Supply current is similar: ADS1115 about 150 µA operating; MCP3428 about 145 µA.
- ADS1115 has an internal reference and a VSSOP-10 package.

Power the ADS1115 from the module +3V3 after the ferrite bead. ADDR to GND selects **0x48**, which does not conflict with the module TMP118 at 0x49. ALERT/RDY is not used.

Use single-ended inputs, ±4.096 V full scale, so inputs up to 3.3 V are inside the range. At that range the LSB is 125 µV.

## 6. Module identification

Each module TMP118 has a factory 48-bit unique ID, used as the **module serial**.

**Module type** is a strap on ADS1115 AIN3:
- Channel A: AIN3 tied to GND. Reading near 0 V means type A.
- Channel B: AIN3 tied to the module +3V3. Reading near 3.3 V means type B.

Firmware treats a reading below 0.5 V as type A, above 2.5 V as type B, and anything else as a fault. The slot does not define the type, so a swapped module is detected. If the type does not match the slot's expected type, flag the session.

## 7. What each module logs

**Channel A**
- AIN0: 12 V bias rail through the existing divider (100 kΩ / 20 kΩ, about 2.0 V at 12 V).
- AIN1: Zener node DC (cathode of the BZX84B10), through a divider if the node can exceed the ADC input limit. R86 = 4.7 MΩ and R87 = 1.2 MΩ (ratio 0.2034): 10 V reads 2.034 V and 12 V reads 2.441 V. The Zener node is a noise source, so the divider is high resistance and filtered, and it is placed so it does not load the noise path more than the existing sense did.
- AIN2: local +2V8_CHA.
- AIN3: type strap, GND.

**Channel B**
- AIN0: LED current, from the existing sense node (TP7 / ADC_ILED).
- AIN1: TIA DC output, which tracks photocurrent and therefore LED aging and optical coupling.
- AIN2: local +2V8_CHB.
- AIN3: type strap, +3V3.

The r1b RP2040 ADC inputs GPIO27 and GPIO28 are freed. GPIO26 remains the pack ADC.

### Packet fields (spec section 6, proposed; spec file not edited)

Keep the r1b fields, and replace the single temperature and the two RP2040 ADC health values:

    unit_id | gps_time | seq_no | channel | raw_bits[] | masked_bits[] | health_flags | pack_v | boot_counter | uptime_ms | reset_reason | mag_xyz (optional) | fw_hash | prev_hash | block_hash
    | slot_a_type | slot_a_serial | slot_a_temp | slot_a_s0 | slot_a_s1 | slot_a_s2
    | slot_b_type | slot_b_serial | slot_b_temp | slot_b_s0 | slot_b_s1 | slot_b_s2

- **slot_x_serial**: 48-bit TMP118 unique ID of the module in that slot.
- **slot_x_temp**: module TMP118 temperature. These are the only logged temperatures.
- Channel A module: s0 = bias rail, s1 = Zener node DC, s2 = local 2.8 V.
- Channel B module: s0 = LED current sense, s1 = TIA DC, s2 = local 2.8 V.
- **slot_x_type**: from the AIN3 strap, or "none" if the slot does not respond.
- Drop r1b **temp** as the only temperature, **vbias** and **led_current** as RP2040 ADC readings. They move into the per-slot fields.

## 8. Grounding and shielding

- Each module has **one deliberate ground connection to the main board: the connector ground pins**. Do not add a second ground through the chassis, a shield, or a mounting screw.
- The shield can on each module is tied to **module GND** only.
- The chassis connects to circuit GND only at the **main board's single star point** (R11 0 Ω, with R10 1 MΩ and C9 10 nF in parallel), as in r1b.
- Module mounting standoffs are **non-conductive (nylon)**, or metal standoffs isolated from both the module ground and the chassis. A metal standoff that touches module GND and the chassis would create a second ground path and a ground loop between modules.
- The main board mounting holes stay on CHASSIS_GND, bonded at the star point.

## 9. Independence

The only shared items are:
- VPACK, +5V and +3V3, each re-regulated or filtered locally on the module (ferrite bead on +3V3, local LDOs from +5V, local decoupling);
- the RP2040, which samples RNG_OUT, drives CH_EN, and reads the I2C buses.

The channels share no analog circuitry, no reference, and no comparator. Slot A and slot B have separate I2C buses, so a fault on one module bus does not block the other module.
