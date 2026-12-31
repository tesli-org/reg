p='build_main.py'
s=open(p).read()
s=s.replace('''    for s in ["I2C0_SDA", "I2C0_SCL", "I2C1_SDA", "I2C1_SCL", "I2C_MAIN_SDA", "I2C_MAIN_SCL"]:
        connect(mcu[s], sns[s])''','''    for s in ["I2C0_SDA", "I2C0_SCL", "I2C_MAIN_SDA", "I2C_MAIN_SCL"]:
        connect(mcu[s], sns[s])
    for s in ["I2C1_SDA", "I2C1_SCL"]:
        wire_to_label(sh, s, mcu[s], side="right", dx=10.16)''')
s=s.replace('''("I2C1_SDA", "bidirectional", "left", 76.20), ("I2C1_SCL", "bidirectional", "left", 86.36)])''','''("I2C1_SDA", "bidirectional", "right", 76.20), ("I2C1_SCL", "bidirectional", "right", 86.36)])''')
s=s.replace('''         ("I2C0_SDA", "bidirectional", "left", 55.88), ("I2C0_SCL", "bidirectional", "left", 66.04),''','''         ("I2C0_SDA", "bidirectional", "right", 55.88), ("I2C0_SCL", "bidirectional", "right", 66.04),''')
s=s.replace('''    # PACK_ADC and CHASSIS_GND by name''','''    for s in ["I2C0_SDA", "I2C0_SCL", "I2C1_SDA", "I2C1_SCL"]:
        wire_to_label(sh, s, mods[s], side="right", dx=10.16)
    # PACK_ADC and CHASSIS_GND by name''')
open(p,'w').write(s)
