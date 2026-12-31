p='sheet_sensors_r2.py'
s=open(p).read()
a=s.index('Place U19 near the noise sources')
b=s.index('meaningful.',a)+len('meaningful.')
s=s[:a]+'Main-board ambient sensor (temp_main), read over GPIO10/11\\nby PIO or bit-banged I2C. Module temperatures come from\\nthe TMP118 on each channel module.'+s[b:]
open(p,'w').write(s)
