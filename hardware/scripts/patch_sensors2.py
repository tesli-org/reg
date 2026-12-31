p='sheet_sensors_r2.py'
s=open(p).read()
s=s.replace('wire_to_label(sh, "I2C0_SCL", u20["1"], side="left", dx=17.78)','wire_to_hlabel(sh, "I2C0_SCL", u20["1"], side="left", shape="bidirectional", dx=17.78)')
s=s.replace('wire_to_label(sh, "I2C0_SDA", u20["11"], side="left", dx=17.78)','wire_to_hlabel(sh, "I2C0_SDA", u20["11"], side="left", shape="bidirectional", dx=17.78)')
s=s.replace('Place U19 near the noise sources (Channel A Zener D3 /\nChannel B TIA U15) so the logged temperature is meaningful.','Main-board ambient sensor (temp_main), read over GPIO10/11\nby PIO or bit-banged I2C. Module temperatures come from\nthe TMP118 on each channel module.')
s=s.replace("# Tie those labels to the hierarchical labels on left (KiCad links same-name local/hlabel on same sheet!)\n","")
open(p,'w').write(s)
