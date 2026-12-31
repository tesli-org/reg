from pathlib import Path
p = Path('/workspace/bohm/kicad/reg-v2/scripts/sheet_mod_cha.py')
s = p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)

rep(" + HOUSEKEEPING +3V3", "")
a=s.index("    # PWR_FLAGs: these rails arrive through passive connector pins")
b=s.index('    sh.text("Pin  Signal    Direction')
s=s[:a]+'''    # PWR_FLAGs for rails arriving through passive connector pins, drawn separately for clarity
    for i, net in enumerate(("VPACK", "+5V", "+3V3", "GND")):
        fx = 104.14 + i * 22.86
        fy = 76.2
        sh.add_pwr("PWR_FLAG", fx, fy)
        sh.wire(fx, fy, fx, fy + 5.08)
        if net == "GND":
            sh.add_pwr("GND", fx, fy + 5.08)
        elif net in ("+5V", "+3V3"):
            sh.wire(fx, fy + 5.08, fx + 5.08, fy + 5.08)
            sh.label(net, fx + 5.08, fy + 5.08)
        else:
            sh.label(net, fx, fy + 5.08, angle=270, justify="right")

''' + s[b:]
rep('500 mm max.", 104, 34, size=1.15)', '500 mm max.", 103, 44, size=1.15)')
rep('SHDN never sees 3.3 V (limit V+ + 0.3 V).", 95, 92, size=1.15)', 'SHDN never sees 3.3 V (limit V+ + 0.3 V).", 110, 106, size=1.15)')
rep('sh.label("CH_EN", 25.4, ch_y, justify="right")','sh.label("CH_EN", 30.48, ch_y, justify="right")')
rep('sh.wire(25.4, ch_y, 45.72, ch_y)','sh.wire(30.48, ch_y, 45.72, ch_y)')
rep('Nylon (non-conductive) standoffs.", 150, 66, size=1.15)', 'Nylon (non-conductive) standoffs.", 164, 39, size=1.15)')
rep('"SH1", "RF SHIELD CAN", 170, 50','"SH1", "RF SHIELD CAN", 170, 62.23')
# shield note must stay left; fix after render if needed

rep('''    add_tp(sh, "TP2", "TP_5V", (ex - 5.08, en[1] + 15.24), dy=0)
    sh.junc(ex - 5.08, en[1] + 15.24)
    # TP2 placed on the vertical +5V wire: test point pin is at its top''',
'''    sh.wire(ex - 5.08, en[1] + 22.86, ex - 15.24, en[1] + 22.86)
    add_tp(sh, "TP2", "TP_5V", (ex - 15.24, en[1] + 22.86), dy=0)
    sh.junc(ex - 5.08, en[1] + 22.86)''')

rep('sh.label("VBIAS_12V", 548.64, out12_y)','sh.label("VBIAS_12V", 543.56, out12_y)')
rep('add_tp(sh, "TP3", "TP_VBIAS", (553.72, out12_y), dy=-7.62)','add_tp(sh, "TP3", "TP_VBIAS", (560.07, out12_y), dy=-7.62)')
rep('sh.junc(553.72, out12_y)','sh.junc(560.07, out12_y)')

# AIN0: route sense branch to the left, away from the page edge
rep('sh.wire(566.42, vb_mid, 576.58, vb_mid)','sh.wire(566.42, vb_mid, 552.45, vb_mid)')
rep('c34 = sh.add_sym("Device:C", "C34", "100nF", 571.5,','c34 = sh.add_sym("Device:C", "C34", "100nF", 560.07,')
rep('sh.wire(571.5, vb_mid, c34["1"][0], c34["1"][1])','sh.wire(560.07, vb_mid, c34["1"][0], c34["1"][1])')
rep('sh.junc(571.5, vb_mid)','sh.junc(560.07, vb_mid)')
rep('sh.label("ADC_VBIAS", 576.58, vb_mid)','sh.label("ADC_VBIAS", 552.45, vb_mid, justify="right")')

# AIN1: put C82 to the right of R87 and the ADC label below C82's branch
rep('''    sh.wire(30.48, zn_mid, 22.86, zn_mid)
    sh.junc(30.48, zn_mid)
    sh.label("ADC_ZENER", 22.86, zn_mid, justify="right")
    sh.wire(22.86, zn_mid, 17.78, zn_mid)
    c82 = sh.add_sym("Device:C", "C82", "100nF", 17.78, zn_mid + 8.89, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(-3.0, -1.5), val_offset=(2.8, 1.5))
    sh.wire(17.78, zn_mid, 17.78, c82["1"][1])''',
'''    sh.wire(30.48, zn_mid, 38.1, zn_mid)
    sh.junc(30.48, zn_mid)
    c82 = sh.add_sym("Device:C", "C82", "100nF", 38.1, zn_mid + 8.89, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(2.8, -1.5), val_offset=(2.8, 1.5))
    sh.wire(38.1, zn_mid, 38.1, c82["1"][1])
    sh.wire(38.1, zn_mid, 38.1, zn_mid)
    sh.label("ADC_ZENER", 30.48, zn_mid, justify="right")''')

rep('sh.rect(15, 305, 580, 388)','sh.rect(15, 305, 465, 400)')
rep('Place near D3, shielded from light.", 110, 392, size=1.15)','Place near D3, shielded from light.", 20, 360, size=1.15)')
rep('"TP15", "TP_GND", 520, 350','"TP15", "TP_GND", 439.42, 350')

# LDO output label to the left of TP14, extend wire so label does not hit TP wire
rep('sh.label("+2V8_CHA", 294.64, u6["5"][1])','sh.label("+2V8_CHA", 278.13, u6["5"][1])')

rep("    with open(os.path.join(OUT_DIR, sh.filename)", "    from mod_cha_layout import tidy_fields\n    tidy_fields(sh)\n\n    with open(os.path.join(OUT_DIR, sh.filename)")
p.write_text(s)
