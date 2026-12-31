p='build_main.py'
s=open(p).read()
s=s.replace('''    for s in ["USB_DP", "USB_DM", "I2C0_SDA", "I2C0_SCL", "I2C1_SDA", "I2C1_SCL", "I2C_MAIN_SDA", "I2C_MAIN_SCL"]:
        connect(mcu[s], sns[s])''','''    for s in ["I2C0_SDA", "I2C0_SCL", "I2C1_SDA", "I2C1_SCL", "I2C_MAIN_SDA", "I2C_MAIN_SCL"]:
        connect(mcu[s], sns[s])
    for s in ["USB_DP", "USB_DM"]:
        wire_to_label(sh, s, mcu[s], side="right", dx=10.16)
        wire_to_label(sh, s, usb[s], side="left", dx=10.16)''')
open(p,'w').write(s)
