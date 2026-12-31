p = '/workspace/bohm/kicad/reg-v2/scripts/sheet_mod_cha.py'
s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)

start = s.index("    # ================= 1. Connector =================")
end = s.index('    sh.text("Pin  Signal    Direction')
new = '''    # ================= 1. Connector =================
    j1 = sh.add_sym("Connector_Generic:Conn_02x06_Odd_Even", "J1", "BHR-12-VUA", 63.5, 55.88,
                    footprint="Connector_IDC:IDC-Header_2x06_P2.54mm_Vertical", mpn="BHR-12-VUA",
                    ref_offset=(1.27, -10.16), val_offset=(1.27, 12.7))
    # odd pins on the left: plain labels, staggered stub lengths
    stub_label(sh, j1["1"], "VPACK", "left", 15.24)
    stub_label(sh, j1["3"], "+5V", "left", 7.62)
    stub_label(sh, j1["5"], "+3V3", "left", 15.24)
    stub_label(sh, j1["7"], "RNG_OUT", "left", 7.62)
    stub_label(sh, j1["9"], "CH_EN", "left", 15.24)
    stub_label(sh, j1["11"], "SCL", "left", 7.62)
    # even pins on the right: SDA on pin 10, all others to a common GND bus
    stub_label(sh, j1["10"], "SDA", "right", 5.08)
    gx = j1["2"][0] + 12.7
    ys = []
    for p in ("2", "4", "6", "8", "12"):
        x, y = j1[p]
        sh.wire(x, y, gx, y)
        ys.append(y)
    gbot = max(ys) + 5.08
    sh.wire(gx, min(ys), gx, gbot)
    for y in ys[1:]:
        sh.junc(gx, y)
    sh.add_pwr("GND", gx, gbot)
    # PWR_FLAGs: these rails arrive through passive connector pins
    vx, vy = j1["1"]
    sh.wire(vx - 15.24, vy, vx - 15.24, vy - 5.08)
    sh.junc(vx - 15.24, vy)
    sh.add_pwr("PWR_FLAG", vx - 15.24, vy - 5.08)
    x5, y5 = j1["3"]
    sh.wire(x5 - 7.62, y5, x5 - 7.62, y5 - 3.81)
    sh.junc(x5 - 7.62, y5)
    sh.add_pwr("PWR_FLAG", x5 - 7.62, y5 - 3.81)
    x3, y3 = j1["5"]
    sh.wire(x3 - 15.24, y3, x3 - 20.32, y3)
    sh.junc(x3 - 15.24, y3)
    sh.add_pwr("PWR_FLAG", x3 - 20.32, y3, angle=270)
    sh.wire(gx, gbot, gx + 6.35, gbot)
    sh.junc(gx, gbot)
    sh.add_pwr("PWR_FLAG", gx + 6.35, gbot, angle=90)

'''
s = s[:start] + new + s[end:]
rep('500 mm max.", 84, 36, size=1.15)', '500 mm max.", 104, 34, size=1.15)')
rep('sh.rect(15, 305, 580, 405)', 'sh.rect(15, 305, 580, 388)')
rep('Divider load 1.7 uA (0.85% of 200 uA bias).", 18, 262, size=1.15)', 'Divider load 1.7 uA (0.85% of 200 uA bias).", 18, 285, size=1.15)')
# C82 moved left of the ADC_ZENER label
rep('''    c82 = sh.add_sym("Device:C", "C82", "100nF", 26.67, zn_mid + 8.89, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(-6.5, -1.5), val_offset=(-6.5, 1.5))
    sh.wire(26.67, zn_mid, 26.67, c82["1"][1])
    sh.junc(26.67, zn_mid)''',
'''    sh.wire(22.86, zn_mid, 17.78, zn_mid)
    c82 = sh.add_sym("Device:C", "C82", "100nF", 17.78, zn_mid + 8.89, footprint=C04, mpn="CL05B104KB54PNC",
                     ref_offset=(-3.0, -1.5), val_offset=(2.8, 1.5))
    sh.wire(17.78, zn_mid, 17.78, c82["1"][1])''')
rep('footprint=FP_FB0402, mpn="BLM15PX601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))\n    wire_to_pwr(sh, "+5V", fb2["1"]',
    'footprint=FP_FB0402, mpn="BLM15PX601SN1D", ref_offset=(0, -3.5), val_offset=(0, 3.5))\n    wire_to_pwr(sh, "+5V", fb2["1"]')
open(p, 'w').write(s)
print('patched')
