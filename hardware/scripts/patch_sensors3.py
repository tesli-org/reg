p='sheet_sensors_r2.py'
s=open(p).read()
s=s.replace('        sh.label("I2C_MAIN_SDA"','    sh.label("I2C_MAIN_SDA"')
s=s.replace('Place U19 near the noise sources (Channel A Zener D3 /\nChannel B TIA U15) so the logged temperature is meaningful.','Main-board ambient sensor (temp_main), read over GPIO10/11\nby PIO or bit-banged I2C. Module temperatures come from\nthe TMP118 on each channel module.')
open(p,'w').write(s)
