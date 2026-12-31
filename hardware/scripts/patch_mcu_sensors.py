import sys
p='sheet_mcu_r2.py'
s=open(p).read()
old=s[s.index('    gpio_map = {'):s.index('    used_pins')]
new='''    gpio_map = {
        "4":  ("RNG_A",        "input"),        # GPIO2  (PIO0 SM0) slot A RNG_OUT
        "5":  ("RNG_B",        "input"),        # GPIO3  (PIO0 SM1) slot B RNG_OUT
        "6":  ("I2C0_SDA",     "bidirectional"),# GPIO4  I2C0 -> slot A
        "7":  ("I2C0_SCL",     "bidirectional"),# GPIO5
        "8":  ("I2C1_SDA",     "bidirectional"),# GPIO6  I2C1 -> slot B
        "9":  ("I2C1_SCL",     "bidirectional"),# GPIO7
        "11": ("CH_EN_A",      "output"),       # GPIO8
        "12": ("CH_EN_B",      "output"),       # GPIO9
        "13": ("I2C_MAIN_SDA", "bidirectional"),# GPIO10 PIO/bit-bang I2C -> main TMP118
        "14": ("I2C_MAIN_SCL", "bidirectional"),# GPIO11
        "38": ("PACK_ADC",     "input"),        # GPIO26_ADC0
    }
'''
s=s.replace(old,new)
s=s.replace('REG v1b \u2014 RP2040 Microcontroller, Flash, Clock & Debug','REG r2 Main \u2014 RP2040 Microcontroller, Flash, Clock & Debug')
i=s.index('    sh.text("RP2040 PIO & TELEMETRY ASSIGNMENT:')
j=s.index('\n',i)
txt = ("RP2040 PIO, I2C & TELEMETRY ASSIGNMENT (r2):\n"
 "- GPIO2 (PIO0 SM0): slot A RNG_OUT; 100k pull-down on the modules sheet\n"
 "- GPIO3 (PIO0 SM1): slot B RNG_OUT; 100k pull-down on the modules sheet\n"
 "- GPIO4/5 (I2C0, 100 kHz): slot A module TMP118 (0x49) + ADS1115 (0x48); optional LIS3MDL (0x1C, DNP)\n"
 "- GPIO6/7 (I2C1, 100 kHz): slot B module TMP118 (0x49) + ADS1115 (0x48)\n"
 "- GPIO8/9: CH_EN_A / CH_EN_B, active high (module off when low, unplugged or MCU in reset)\n"
 "- GPIO10/11: PIO or bit-banged I2C to the main-board TMP118 (0x49, ambient)\n"
 "- GPIO26/ADC0: PACK_ADC. GPIO27/28 (ADC1/2), GPIO12-14 and GPIO29: spare")
s=s[:i]+'    sh.text('+repr(txt)+', 275, 225, size=1.25)'+s[j:]
open(p,'w').write(s)

p='sheet_sensors_r2.py'
s=open(p).read()
s=s.replace('wire_to_hlabel(sh, "I2C0_SDA", u19["B1"]','wire_to_hlabel(sh, "I2C_MAIN_SDA", u19["B1"]')
s=s.replace('wire_to_hlabel(sh, "I2C0_SCL", u19["B2"]','wire_to_hlabel(sh, "I2C_MAIN_SCL", u19["B2"]')
s=s.replace('sh.label("I2C0_SDA", u19["B1"][0] - 25.4, u19["B1"][1], justify="right")','sh.label("I2C_MAIN_SDA", u19["B1"][0] - 25.4, u19["B1"][1], justify="right")')
s=s.replace('sh.label("I2C0_SCL", u19["B2"][0] - 25.4, u19["B2"][1], justify="right")','sh.label("I2C_MAIN_SCL", u19["B2"][0] - 25.4, u19["B2"][1], justify="right")')
s=s.replace('REG v1 \u2014 Sensors (TMP118M \u00b10.1\u00b0C Temp & Optional LIS3MDL Mag)','REG r2 Main \u2014 Sensors (TMP118M ambient on PIO I2C; optional LIS3MDL)')
s=s.replace('Place U19 near the noise sources (Channel A Zener D3 /\nChannel B TIA U15) so the logged temperature is meaningful.','Main-board ambient sensor (temp_main). Module temperatures\ncome from the TMP118 on each channel module.')
open(p,'w').write(s)
